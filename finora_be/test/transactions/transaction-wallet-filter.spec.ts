import { TransactionRepository } from '../../src/modules/transactions/repositories/transaction.repository';

describe('transaction wallet filter', () => {
  it('keeps the accessible account constraint while filtering by wallet', async () => {
    const qb = {
      leftJoinAndSelect: jest.fn().mockReturnThis(), where: jest.fn().mockReturnThis(),
      andWhere: jest.fn().mockReturnThis(), orderBy: jest.fn().mockReturnThis(),
      addOrderBy: jest.fn().mockReturnThis(), skip: jest.fn().mockReturnThis(),
      take: jest.fn().mockReturnThis(), getManyAndCount: jest.fn().mockResolvedValue([[], 0]),
    };
    const repo = new TransactionRepository({ createQueryBuilder: jest.fn().mockReturnValue(qb) } as any);
    await repo.findPaged({ page: 1, limit: 30, walletId: 'wallet-1' }, ['account-1']);
    expect(qb.where).toHaveBeenCalledWith('t.accountId IN (:...accessibleAccountIds)', { accessibleAccountIds: ['account-1'] });
    expect(qb.andWhere).toHaveBeenCalledWith('account.walletId = :walletId', { walletId: 'wallet-1' });
  });
});
