import { MigrationInterface, QueryRunner } from 'typeorm';

export class SeedFriendsPermissions1799300000000 implements MigrationInterface {
  name = 'SeedFriendsPermissions1799300000000';

  public async up(queryRunner: QueryRunner): Promise<void> {
    await queryRunner.query(`
      INSERT INTO "permissions" ("code", "name", "resource", "action", "description")
      VALUES
        ('FRIENDS_READ', 'Xem danh sách chặn', 'friends', 'read', 'Xem danh sách người dùng đã chặn'),
        ('FRIENDS_UPDATE', 'Chặn và gỡ chặn', 'friends', 'update', 'Chặn hoặc gỡ chặn người dùng')
      ON CONFLICT ("code") DO NOTHING
    `);

    await queryRunner.query(`
      INSERT INTO "role_permissions" ("role_id", "permission_id")
      SELECT r.id, p.id
      FROM "roles" r
      CROSS JOIN "permissions" p
      WHERE r.code = 'USER' AND p.code IN ('FRIENDS_READ', 'FRIENDS_UPDATE')
      ON CONFLICT ("role_id", "permission_id") DO NOTHING
    `);
  }

  public async down(queryRunner: QueryRunner): Promise<void> {
    await queryRunner.query(`
      DELETE FROM "role_permissions"
      WHERE "permission_id" IN (
        SELECT id FROM "permissions"
        WHERE "code" IN ('FRIENDS_READ', 'FRIENDS_UPDATE')
      )
    `);
    await queryRunner.query(`
      DELETE FROM "permissions"
      WHERE "code" IN ('FRIENDS_READ', 'FRIENDS_UPDATE')
    `);
  }
}
