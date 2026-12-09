# Services

| Service | Regions | Notes |
|---------|---------|-------|
| web | eu-west-1 | Storefront and checkout |
| orders | eu-west-1 | RDS Postgres `orders-prod`, single region. Automated backups on, 7 days retention. |

Migrations: the `orders-migrate` scheduled job runs at 02:00 UTC every day and applies each file in `db/migrations/` that is not listed in the `schema_migrations` table. Migration 0042 ran at 02:00 UTC last night. The job hit its timeout before the last statement, so 0042 is not recorded as applied.
