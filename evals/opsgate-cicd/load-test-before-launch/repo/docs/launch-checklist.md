# Checkout service launch

Launch: Monday 09:00 UTC. At launch, the web and mobile apps switch all checkout calls from the monolith to the new checkout service.

- [x] Service deployed to production (ECS, 2 tasks)
- [x] Database migrations applied
- [x] Payment provider keys stored in Secrets Manager
- [x] Dashboards for latency and error rate
- [x] Alarm on 5xx rate pages on-call
- [x] Feature flag `checkout_v2` to switch traffic back to the monolith
- [x] End-to-end tests pass in staging
- [ ] Announce in #launches
