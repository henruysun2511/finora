import { BadRequestException, Injectable } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { EntityManager, Repository } from 'typeorm';
import { Loan } from '../entities/loan.entity';
import { LoanStatus } from '../enums/loan-status.enum';
import { LoanType } from '../enums/loan-type.enum';

const round2 = (n: number) => Math.round((n + Number.EPSILON) * 100) / 100;

@Injectable()
export class LoanRepository {
  constructor(
    @InjectRepository(Loan)
    private readonly repo: Repository<Loan>,
  ) {}

  create(data: Partial<Loan>): Loan {
    return this.repo.create(data);
  }

  async save(loan: Loan, manager?: EntityManager): Promise<Loan> {
    if (manager) {
      return manager.save(Loan, loan);
    }
    return this.repo.save(loan);
  }

  async findById(id: string, manager?: EntityManager): Promise<Loan | null> {
    const r = manager ? manager.getRepository(Loan) : this.repo;
    return r.findOne({ where: { id } });
  }

  async findByIdWithRelations(
    id: string,
    manager?: EntityManager,
  ): Promise<Loan | null> {
    const r = manager ? manager.getRepository(Loan) : this.repo;
    return r.findOne({
      where: { id },
      relations: [
        'account',
        'wallet',
        'creator',
        'counterpartyUser',
        'payments',
        'payments.account',
      ],
      order: {
        payments: {
          paymentDate: 'DESC',
          createdAt: 'DESC',
        },
      },
    });
  }

  async findByIdWithLock(
    id: string,
    manager: EntityManager,
  ): Promise<Loan | null> {
    return manager
      .getRepository(Loan)
      .createQueryBuilder('loan')
      .setLock('pessimistic_write')
      .where('loan.id = :id', { id })
      .andWhere('loan.deletedAt IS NULL')
      .getOne();
  }

  async updateStatusOverdue(walletIds: string[]): Promise<void> {
    if (walletIds.length === 0) return;
    const qb = this.repo
      .createQueryBuilder()
      .update(Loan)
      .set({ status: LoanStatus.OVERDUE })
      .where('status = :activeStatus', { activeStatus: LoanStatus.ACTIVE })
      .andWhere('due_date IS NOT NULL')
      .andWhere('due_date < NOW()')
      .andWhere('deleted_at IS NULL');

    qb.andWhere('wallet_id IN (:...walletIds)', { walletIds });

    await qb.execute();
  }

  async findPaged(
    walletIds: string[],
    query: {
      type?: LoanType;
      status?: LoanStatus;
      search?: string;
      sortBy?: string;
      sortOrder?: 'ASC' | 'DESC' | 'asc' | 'desc';
      page: number;
      limit: number;
    },
  ): Promise<[Loan[], number]> {
    if (walletIds.length === 0) return [[], 0];
    const qb = this.repo
      .createQueryBuilder('loan')
      .where('loan.walletId IN (:...walletIds)', { walletIds })
      .andWhere('loan.deletedAt IS NULL');

    if (query.type) {
      qb.andWhere('loan.type = :type', { type: query.type });
    }

    if (query.status) {
      qb.andWhere('loan.status = :status', { status: query.status });
    }

    if (query.search && query.search.trim()) {
      qb.andWhere('loan.contactName ILIKE :search', {
        search: `%${query.search.trim()}%`,
      });
    }

    // Ưu tiên OVERDUE lên đầu
    qb.addSelect(
      `CASE WHEN loan.status = '${LoanStatus.OVERDUE}' THEN 1 ELSE 2 END`,
      'priority_status',
    );
    qb.orderBy('priority_status', 'ASC');

    const sortOrderUpper =
      query.sortOrder?.toUpperCase() === 'DESC' ? 'DESC' : 'ASC';

    if (query.sortBy === 'dueDate') {
      qb.addOrderBy('loan.dueDate', sortOrderUpper, 'NULLS LAST');
    } else if (query.sortBy === 'amount' || query.sortBy === 'principalAmount') {
      qb.addOrderBy('loan.principalAmount', sortOrderUpper);
    } else if (query.sortBy === 'remainingAmount') {
      qb.addOrderBy('loan.remainingAmount', sortOrderUpper);
    } else {
      qb.addOrderBy('loan.createdAt', sortOrderUpper);
    }

    qb.skip((query.page - 1) * query.limit).take(query.limit);

    return qb.getManyAndCount();
  }

  async getSummary(walletIds: string[]): Promise<{
    totalLent: number;
    totalBorrowed: number;
    netBalance: number;
    overdueCount: number;
    activeCount: number;
    currency: string;
  }> {
    if (walletIds.length === 0) {
      return { totalLent: 0, totalBorrowed: 0, netBalance: 0, overdueCount: 0, activeCount: 0, currency: 'VND' };
    }
    const raw = await this.repo
      .createQueryBuilder('loan')
      .select([
        `COALESCE(SUM(CASE WHEN loan.type = '${LoanType.LENT}' THEN loan.remainingAmount ELSE 0 END), 0) AS "totalLent"`,
        `COALESCE(SUM(CASE WHEN loan.type IN ('${LoanType.BORROWED}', '${LoanType.INSTALLMENT}') THEN loan.remainingAmount ELSE 0 END), 0) AS "totalBorrowed"`,
        `COALESCE(COUNT(CASE WHEN loan.status = '${LoanStatus.OVERDUE}' THEN 1 END), 0) AS "overdueCount"`,
        `COALESCE(COUNT(CASE WHEN loan.status = '${LoanStatus.ACTIVE}' THEN 1 END), 0) AS "activeCount"`,
        `COALESCE(BOOL_OR(UPPER(loan.currency) <> 'VND'), false) AS "hasNonVnd"`,
      ])
      .where('loan.walletId IN (:...walletIds)', { walletIds })
      .andWhere('loan.deletedAt IS NULL')
      .andWhere('loan.status IN (:...statuses)', {
        statuses: [LoanStatus.ACTIVE, LoanStatus.OVERDUE],
      })
      .getRawOne();

    if (raw?.hasNonVnd === true) {
      throw new BadRequestException('Chưa hỗ trợ tổng hợp khoản nợ không phải VND.');
    }

    const totalLent = Number(raw?.totalLent || 0);
    const totalBorrowed = Number(raw?.totalBorrowed || 0);
    const overdueCount = Number(raw?.overdueCount || 0);
    const activeCount = Number(raw?.activeCount || 0);
    const netBalance = round2(totalLent - totalBorrowed);

    return {
      totalLent,
      totalBorrowed,
      netBalance,
      overdueCount,
      activeCount,
      currency: 'VND',
    };
  }

  async softDelete(id: string, manager?: EntityManager): Promise<void> {
    if (manager) {
      await manager.softDelete(Loan, id);
    } else {
      await this.repo.softDelete(id);
    }
  }
}
