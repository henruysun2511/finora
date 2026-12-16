// test/exchange-rates/exchange-rates.service.spec.ts
import { ExchangeRatesService } from '../../src/modules/exchange-rates/exchange-rates.service';
import { UnsupportedCurrencyException } from '../../src/modules/exchange-rates/exceptions/exchange-rate.exception';

describe('ExchangeRatesService', () => {
  let service: ExchangeRatesService;
  const originalFetch = global.fetch;

  beforeEach(() => {
    service = new ExchangeRatesService();
  });

  afterEach(() => {
    global.fetch = originalFetch;
    jest.clearAllMocks();
  });

  describe('getExchangeRate', () => {
    it('trả về tỷ giá 1:1 khi cùng một loại tiền tệ', async () => {
      const result = await service.getExchangeRate('VND', 'VND');
      expect(result.from).toBe('VND');
      expect(result.to).toBe('VND');
      expect(result.rate).toBe(1);
      expect(result.inverseRate).toBe(1);
      expect(result.isEstimated).toBe(false);
    });

    it('ném lỗi UnsupportedCurrencyException khi mã tiền tệ không hợp lệ', async () => {
      await expect(service.getExchangeRate('VIETNAMDONG', 'USD')).rejects.toBeInstanceOf(
        UnsupportedCurrencyException,
      );
      await expect(service.getExchangeRate('VND', '12')).rejects.toBeInstanceOf(
        UnsupportedCurrencyException,
      );
    });

    it('lấy tỷ giá thành công từ API bên ngoài (live)', async () => {
      global.fetch = jest.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          result: 'success',
          base_code: 'USD',
          rates: {
            VND: 25400,
            EUR: 0.92,
          },
        }),
      } as any);

      const result = await service.getExchangeRate('USD', 'VND');
      expect(global.fetch).toHaveBeenCalledTimes(1);
      expect(result.from).toBe('USD');
      expect(result.to).toBe('VND');
      expect(result.rate).toBe(25400);
      expect(result.inverseRate).toBeCloseTo(1 / 25400, 6);
      expect(result.source).toBe('live');
      expect(result.isEstimated).toBe(false);
    });

    it('sử dụng cache cho các lần gọi tiếp theo trong thời gian TTL', async () => {
      global.fetch = jest.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          result: 'success',
          base_code: 'USD',
          rates: {
            VND: 25400,
          },
        }),
      } as any);

      const firstCall = await service.getExchangeRate('USD', 'VND');
      expect(firstCall.source).toBe('live');

      const secondCall = await service.getExchangeRate('USD', 'VND');
      expect(secondCall.source).toBe('cache');
      expect(secondCall.rate).toBe(25400);
      // Không gọi fetch lần thứ 2
      expect(global.fetch).toHaveBeenCalledTimes(1);
    });

    it('ưu tiên đọc tỷ giá từ Redis cache nếu có sẵn', async () => {
      const mockRedisService = {
        isReady: true,
        get: jest.fn().mockResolvedValue({
          timestamp: Date.now(),
          rates: { VND: 25400 },
        }),
        set: jest.fn(),
      } as any;

      const redisAwareService = new ExchangeRatesService(mockRedisService);
      const result = await redisAwareService.getExchangeRate('USD', 'VND');

      expect(mockRedisService.get).toHaveBeenCalledWith('fx:rates:USD');
      expect(result.source).toBe('cache');
      expect(result.rate).toBe(25400);
    });

    it('lưu tỷ giá vào Redis sau khi fetch từ API ngoài', async () => {
      global.fetch = jest.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          result: 'success',
          base_code: 'USD',
          rates: { VND: 25400 },
        }),
      } as any);

      const mockRedisService = {
        isReady: true,
        get: jest.fn().mockResolvedValue(null),
        set: jest.fn().mockResolvedValue(true),
      } as any;

      const redisAwareService = new ExchangeRatesService(mockRedisService);
      await redisAwareService.getExchangeRate('USD', 'VND');

      expect(mockRedisService.set).toHaveBeenCalledWith(
        'fx:rates:USD',
        expect.objectContaining({ rates: { VND: 25400 } }),
        3600,
      );
    });

    it('báo lỗi khi API bên ngoài bị lỗi và không có tỷ giá đã lưu', async () => {
      global.fetch = jest.fn().mockRejectedValue(new Error('Network connection timeout'));
      await expect(service.getExchangeRate('USD', 'VND')).rejects.toThrow('Không có tỷ giá thực tế');
    });

    it('không tính quy đổi từ tỷ giá giả khi không có dữ liệu', async () => {
      global.fetch = jest.fn().mockRejectedValue(new Error('API Down'));
      await expect(service.convert(100, 'VND', 'USD')).rejects.toThrow('Không có tỷ giá thực tế');
    });
  });

  describe('convert', () => {
    it('giữ độ chính xác tỷ giá nhỏ khi tính số tiền nhận', async () => {
      global.fetch = jest.fn().mockResolvedValue({
        ok: true,
        json: async () => ({ result: 'success', rates: { USD: 1 / 25450 } }),
      } as any);
      const result = await service.convert(1_000_000, 'VND', 'USD');
      expect(result.convertedAmount).toBe(39.29);
      expect(result.rate).toBeCloseTo(1 / 25450, 12);
    });
    it('tính toán số tiền quy đổi chính xác theo tỷ giá', async () => {
      global.fetch = jest.fn().mockResolvedValue({
        ok: true,
        json: async () => ({
          result: 'success',
          base_code: 'USD',
          rates: {
            VND: 25400,
          },
        }),
      } as any);

      const result = await service.convert(100, 'USD', 'VND');
      expect(result.amount).toBe(100);
      expect(result.rate).toBe(25400);
      expect(result.convertedAmount).toBe(2_540_000);
    });
  });
});
