# Architecture

- `orders-api`: FastAPI on ECS Fargate behind an ALB. Writes orders to Aurora PostgreSQL.
- `inventory`: separate team's service on ECS, 3 tasks, its own PostgreSQL database. Exposes `POST /reservations`.
- Flash sales and marketing emails send order traffic up about 10x within a few minutes. Inventory latency climbs, then orders-api requests time out and customers see 502s.
