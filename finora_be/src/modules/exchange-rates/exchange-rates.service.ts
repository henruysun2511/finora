// src/modules/exchange-rates/exchange-rates.service.ts
import { Injectable, Logger, Optional, ServiceUnavailableException } from '@nestjs/common';
import { ExchangeRateConfig } from '../../config/exchange-rate.config';
import {
  ConvertCurrencyResponseDto,
  ExchangeRateResponseDto,
} from './dto/response/exchange-rate-response.dto';
import { UnsupportedCurrencyException } from './exceptions/exchange-rate.exception';
import { RedisService } from '../../infrastructures/redis/redis.service';

interface CachedRates {
  timestamp: number;
  rates: Record<string, number>;
}

const round2 = (n: number) => Math.round((n + Number.EPSILON) * 100) / 100;

@Injectable()
export class ExchangeRatesService {
  private readonly logger = new Logger(ExchangeRatesService.name);
  private readonly localCache = new Map<string, CachedRates>();

  constructor(
    @Optional()
    private readonly redisService?: RedisService,
  ) {}

  /**
   * Lấy tỷ giá giữa 2 đồng tiền (from -> to).
   *
   * @param from - Mã tiền tệ nguồn (ví dụ: 'VND')
   * @param to - Mã tiền tệ đích (ví dụ: 'USD')
   * @returns ExchangeRateResponseDto
   */
  async getExchangeRate(from: string, to: string): Promise<ExchangeRateResponseDto> {
    const base = from.trim().toUpperCase();
    const target = to.trim().toUpperCase();

    this.validateCurrencyCode(base);
    this.validateCurrencyCode(target);

    // Cùng loại tiền tệ -> tỷ giá 1:1
    if (base === target) {
      return {
        from: base,
        to: target,
        rate: 1,
        inverseRate: 1,
        updatedAt: new Date(),
        source: 'live',
        isEstimated: false,
      };
    }

    const { rate, inverseRate, source, isEstimated, updatedAt } = await this.resolveRate(
      base,
      target,
    );

    return {
      from: base,
      to: target,
      rate,
      inverseRate,
      updatedAt,
      source,
      isEstimated,
    };
  }

  /**
   * Tính toán quy đổi số tiền từ đồng tiền nguồn sang đích.
   *
   * @param amount - Số tiền cần đổi (theo currency nguồn)
   * @param from - Mã tiền tệ nguồn
   * @param to - Mã tiền tệ đích
   * @returns ConvertCurrencyResponseDto
   */
  async convert(amount: number, from: string, to: string): Promise<ConvertCurrencyResponseDto> {
    const rateInfo = await this.getExchangeRate(from, to);
    const convertedAmount = round2(amount * rateInfo.rate);

    return {
      ...rateInfo,
      amount,
      convertedAmount,
    };
  }

  // ---------------------------------------------------------------- private helpers

  private validateCurrencyCode(code: string): void {
    if (!/^[A-Z]{3}$/.test(code)) {
      throw new UnsupportedCurrencyException(code);
    }
  }

  private async getCachedRates(base: string): Promise<CachedRates | null> {
    const cacheKey = `fx:rates:${base}`;

    // 1. Thử lấy từ Redis
    if (this.redisService?.isReady) {
      try {
        const redisData = await this.redisService.get<CachedRates>(cacheKey);
        if (redisData && redisData.rates) {
          return redisData;
        }
      } catch (err: any) {
        this.logger.warn(`Lỗi đọc Redis cache cho key "${cacheKey}": ${err?.message}`);
      }
    }

    // 2. Thử lấy từ Local In-Memory Cache
    return this.localCache.get(base) ?? null;
  }

  private async setCachedRates(base: string, data: CachedRates): Promise<void> {
    const cacheKey = `fx:rates:${base}`;
    const ttlSeconds = ExchangeRateConfig.CACHE_TTL_SECONDS;

    // 1. Lưu vào Redis
    if (this.redisService?.isReady) {
      try {
        await this.redisService.set(cacheKey, data, ttlSeconds);
      } catch (err: any) {
        this.logger.warn(`Lỗi ghi Redis cache cho key "${cacheKey}": ${err?.message}`);
      }
    }

    // 2. Lưu vào Local In-Memory Cache dự phòng
    this.localCache.set(base, data);
  }

  private async resolveRate(
    base: string,
    target: string,
  ): Promise<{
    rate: number;
    inverseRate: number;
    source: 'live' | 'cache' | 'fallback';
    isEstimated: boolean;
    updatedAt: Date;
  }> {
    const now = Date.now();
    const cached = await this.getCachedRates(base);

    // 1. Kiểm tra cache còn hạn (TTL cấu hình)
    if (cached && now - cached.timestamp < ExchangeRateConfig.CACHE_TTL_SECONDS * 1000) {
      const targetRate = cached.rates[target];
      if (targetRate !== undefined) {
        return {
          rate: targetRate,
          inverseRate: 1 / targetRate,
          source: 'cache',
          isEstimated: false,
          updatedAt: new Date(cached.timestamp),
        };
      }
    }

    // 2. Gọi API bên ngoài lấy tỷ giá mới nhất
    try {
      const fetchedRates = await this.fetchFromExternalApi(base);
      await this.setCachedRates(base, { timestamp: now, rates: fetchedRates });

      const targetRate = fetchedRates[target];
      if (targetRate !== undefined) {
        return {
          rate: targetRate,
          inverseRate: 1 / targetRate,
          source: 'live',
          isEstimated: false,
          updatedAt: new Date(now),
        };
      }
    } catch (error: any) {
      this.logger.warn(
        `Không thể tải tỷ giá từ API ngoài cho base "${base}": ${error?.message}.`,
      );
    }

    // 3. Fallback cấp 1: Dùng cache cũ (dù đã quá TTL) nếu có
    if (cached && cached.rates[target] !== undefined) {
      const targetRate = cached.rates[target];
      return {
        rate: targetRate,
        inverseRate: 1 / targetRate,
        source: 'cache',
        isEstimated: true,
        updatedAt: new Date(cached.timestamp),
      };
    }

    throw new ServiceUnavailableException('Không có tỷ giá thực tế. Vui lòng thử lại sau.');
  }

  private async fetchFromExternalApi(base: string): Promise<Record<string, number>> {
    const apiUrl = ExchangeRateConfig.API_URL;
    const url = `${apiUrl}/${base}`;

    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), ExchangeRateConfig.TIMEOUT_MS);

    try {
      const response = await fetch(url, { signal: controller.signal });
      if (!response.ok) {
        throw new Error(`HTTP ${response.status} ${response.statusText}`);
      }

      const data: any = await response.json();
      if (data?.result !== 'success' || !data?.rates) {
        throw new Error(`Phản hồi API tỷ giá không hợp lệ`);
      }

      return data.rates as Record<string, number>;
    } finally {
      clearTimeout(timeoutId);
    }
  }

}
