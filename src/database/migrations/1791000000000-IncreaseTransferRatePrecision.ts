import { MigrationInterface, QueryRunner } from 'typeorm';

export class IncreaseTransferRatePrecision1791000000000 implements MigrationInterface {
  async up(queryRunner: QueryRunner): Promise<void> {
    await queryRunner.query('ALTER TABLE "transfers" ALTER COLUMN "exchange_rate" TYPE numeric(24,12)');
  }

  async down(queryRunner: QueryRunner): Promise<void> {
    await queryRunner.query('ALTER TABLE "transfers" ALTER COLUMN "exchange_rate" TYPE numeric(15,6)');
  }
}
