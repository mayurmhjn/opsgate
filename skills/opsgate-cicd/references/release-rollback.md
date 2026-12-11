# Releases and rollback
Last verified: 2026-12-11

## Building and promoting

- Build the artifact once, then promote that same digest from one environment to the next (for example dev, staging, prod). Never rebuild per environment.
- Each environment has its own deploy role and its own protected environment.
- Every deploy ends with a verify step in the pipeline: health checks, then a smoke test of the main user flows.
- Staging mirrors production configuration (engine and runtime versions, topology such as a CDN, feature flags), only smaller and never production data or secrets, so a staging pass means something. When production fails after staging passed, list each difference as a likely cause.
- Keep each workflow step short. Long shell logic goes in a script or make target in the repository that also runs locally. When adding to a long inline block, propose that move.
- Before a launch or a large traffic switch, run a load test at the expected peak, with pass criteria (for example p99 latency and error rate) agreed beforehand. Run it against a production-like environment with paid third-party calls stubbed or mocked, and get the user's yes before sending load to production or any shared environment.

## Choosing a release strategy

Compare these against the team's needs: downtime tolerance, how quickly a bad release must be caught, cost of running two versions, and whether the platform supports traffic shifting.

| Strategy | How it works | Good for | Cost |
|----------|--------------|----------|------|
| Rolling | Replace instances or tasks a few at a time | Most stateless services | Low. A bad version reaches users gradually |
| Blue/green | Run the new version alongside the old one, switch traffic, keep the old one for fast rollback | Fast, clean rollback | Two environments during the switch |
| Canary | Send a small share of traffic to the new version, watch metrics, then widen | Catching problems with real traffic | Needs traffic shifting and good metrics |

All three run the old and new versions against the same database at some point. The schema and any APIs between services must work with both versions (see migrations below).

Whichever one you choose, tie automatic rollback to health checks and alarms (error rate, latency), not only to deploy success.

## ECS deploy guards

- The deployment circuit breaker catches only tasks that fail to start or fail health checks. An image that passes health checks but serves errors gets through.
- Add service `alarms` with `enable` and `rollback` on target 5XX (`HTTPCode_Target_5XX_Count`), latency (`TargetResponseTime`), and load balancer 5XX (`HTTPCode_ELB_5XX_Count`) or `TargetConnectionErrorCount`, to catch hung or connection-dropping images.
- Alarms need the `ECS` deployment controller. With `CODE_DEPLOY`, put them on the deployment group.
- ECS watches alarms only during the deploy and its bake time. If any alarm is in `ALARM` when the deploy starts, ECS skips all alarm checks for that deploy. Later problems still need paging.
- Automatic rollback comes only from these alarms or the circuit breaker. A guard step missing its input, such as an unset smoke-test URL, fails the job and never triggers a rollback.
- Manual rollback needs a person's yes, or a manual workflow behind the production approval: `aws ecs update-service --cluster <cluster> --service <service> --task-definition <family>:<revision>`. Target an `ACTIVE` revision and never rebuild. Then check the primary deployment runs that revision with `rolloutState` `COMPLETED`, not just stable.
- If Terraform sets `task_definition` without `ignore_changes`, update the code too, or the next apply redeploys the bad revision.

## Rollback checklist

1. **Find the last known-good artifact.** List the deployed images or packages, confirm the tag or digest, and check the artifact still exists, since registry lifecycle rules can expire or archive old images, and an archived image can't be pulled until it is restored. Redeploy it through the normal deploy path. Don't rebuild from old source, because builds aren't guaranteed to be reproducible.
2. **Stop automatic deploys** while you roll back, so a push to the main branch can't redeploy the bad version or replace the pending rollback.
3. **Check what else changed.** Database migrations, config, secrets, feature flags, infrastructure. A migration that dropped or renamed something can make the old version fail even after a clean redeploy.
4. **Protect data first.** Take a database snapshot or backup before running any corrective change to the database.
5. **Get a yes.** Show the exact command or workflow run, the artifact it deploys, and any database steps, then wait for an explicit yes. Re-running a failed production deploy is also a deploy.
6. **Verify.**
   - The deploy finished and the service is stable.
   - Health checks pass.
   - Error rate and latency are back to normal.
   - The broken user flow works again, checked with a smoke test.
7. **Follow up.** Turn automatic deploys back on once the fix is ready, record what happened, and fix forward.

## Migrations that keep rollback possible

Use expand and contract:

1. **Expand:** add the new columns or tables, without removing anything.
2. **Migrate:** backfill the new structure, and have the code write to both while reads move over.
3. **Contract:** remove the old structure only in a later release, once a rollback to the old code is no longer needed.

Never ship a destructive migration in the same release as the code that stops using the old structure.
