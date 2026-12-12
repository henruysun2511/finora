import { CategoriesService } from '../../src/modules/categories/categories.service';
import { CategoryRepository } from '../../src/modules/categories/repositories/category.repository';
import { CategoryType } from '../../src/modules/categories/enums/category-type.enum';

describe('system loan categories', () => {
  it('queries system categories inside the transaction without a user UUID', async () => {
    const query = {
      where: jest.fn().mockReturnThis(),
      andWhere: jest.fn().mockReturnThis(),
      getOne: jest.fn().mockResolvedValue(null),
    };
    const manager = { getRepository: jest.fn().mockReturnValue({
      createQueryBuilder: jest.fn().mockReturnValue(query),
    }) };
    const repository = new CategoryRepository({} as any);
    await repository.findSystemByNameAndType('Cho vay', CategoryType.EXPENSE, manager as any);
    expect(query.andWhere).toHaveBeenCalledWith('category.isDefault = :isDefault', { isDefault: true });
    expect(query.andWhere).not.toHaveBeenCalledWith(expect.stringContaining('userId'), expect.anything());
    expect(manager.getRepository).toHaveBeenCalled();
  });

  it('reuses an existing system category and creates one if absent', async () => {
    const existing = { id: 'existing' };
    const created = { id: 'created' };
    const repository = {
      findSystemByNameAndType: jest.fn().mockResolvedValueOnce(existing).mockResolvedValueOnce(null),
      create: jest.fn().mockReturnValue(created),
      save: jest.fn().mockResolvedValue(created),
    };
    const service = new CategoriesService(repository as any, {} as any);
    const manager = {} as any;
    await expect(service.findOrCreateSystemCategory('Cho vay', CategoryType.EXPENSE, manager)).resolves.toBe(existing);
    await expect(service.findOrCreateSystemCategory('Cho vay', CategoryType.EXPENSE, manager)).resolves.toBe(created);
    expect(repository.save).toHaveBeenCalledWith(created, manager);
  });
});
