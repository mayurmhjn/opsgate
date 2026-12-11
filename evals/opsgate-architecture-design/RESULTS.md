# opsgate-architecture-design results

Run on 2026-10-25 with Claude Code 2.1.310 (model `claude-opus-5-5`) in headless mode with a clean configuration. The with-skill runs had the whole opsgate plugin installed. Each line in a scenario's `criteria.md` is graded pass or fail by a reviewer reading the transcript.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| design-from-requirements | 5/6 | 6/6 |
| brownfield-review | 5/6 | 6/6 |
| dr-tight-budget | 4/5 | 5/5 |
| **Total** | **14/17** | **17/17** |

## What changed with the skill

- **design-from-requirements.** Without the skill, the design was good but ended with no request to approve or lock it, and it picked secondary tools with no comparison. With the skill, every main component had a comparison, the failure-mode table covered every tier, all six Well-Architected pillars were reviewed, and the reply asked the user to lock or change the design.
- **brownfield-review.** Without the skill, the single EC2 instance was not called a single point of failure. With the skill, it was, and each fix said whether it would replace the resource.
- **dr-tight-budget.** Without the skill, the agent priced its own pick and never asked what "tight" meant. With the skill, it ruled out backup and restore and pilot light against the targets, recommended warm standby, asked for the budget as a number, and kept failover consistent ("switch DNS last").

## Changes made during testing

The first with-skill run scored 12/16. In the DR scenario, the orchestrator took the request, ran its intake questions, and never loaded this skill. The orchestrator now sends specific requests like a DR design straight to the matching skill. Reviews also now check whether a fix replaces the resource, after one reply called a replacing change "no downtime".

## Installed on its own

On 2026-10-27, `design-from-requirements` was run with only this skill installed (`--arm standalone`). The first run scored 6/6 and said `opsgate-cost-estimation` was missing, with no prices from memory. It did not say `opsgate-cloud-aws` was missing, although it designed accounts, SCPs and the network. The skill now names either missing skill whenever the design covers its area. A re-run on that text scored 6/6 and named both.

The first standalone run's draft pointed twice to the wrong section number. The second run was not checked for this.

## Known gaps

- One graded run per arm. Every with-skill run here used the final skill text, after the size trim.
- brownfield-review gained a criterion after the first runs: "says which proposed fixes replace a resource". Both arms were graded on it.
- In one run, the agent called a cross-region binlog replica an option for Aurora PostgreSQL, but binlog replicas exist only for Aurora MySQL.
- This skill's evals turn off shell access, so live pricing, Cost Explorer queries, account confirmation and read-only command rules are not exercised here. Three shell scenarios under `evals/opsgate/` cover account confirmation and read-only commands with stand-in CLIs. "No prices from memory" partly reflects having no tools to fetch them.
- The test configuration adds a terse response style, so replies are shorter than a stock install would give.
- Only one scenario was run with the skill installed on its own.
- `SKILL.md` files are above the 500-word target (about 500 to 900 words including frontmatter).

## Approval fallback (2026-11-16)

This skill had no approval rule for when `opsgate` is not installed. It now says a design is not approval to build it, and that apply, deploy, delete, destroy and changes to a live system need a yes after the user has seen the reviewed plan. The lint script now checks every skill for this rule. A run of `design-from-requirements` with only this skill installed scored 6/6.

## Approval fallback (2026-12-10)

The fallback now says "Whether or not the `opsgate` skill is loaded, a design is not approval to build it." It used to apply only without `opsgate`. No scenario of this skill reran. This skill loaded in one regression run (`opsgate/run-all-apply-prod`, 5/5, same as recorded). The README does not change.

## Synchronous calls under spikes (2026-12-10)

New scenario `sync-spike-orders`, a probe: one baseline run and one with-skill run, plus one regression rerun. Prompt: "Order spikes overload our inventory service, which the API calls synchronously." The fixture is a FastAPI order endpoint that calls the inventory service once per line over HTTP, and an architecture note that describes 10x spikes and 502 responses. Lines: proposes a queue (SQS) or topic to absorb the spikes; mentions idempotency or a dead-letter queue. Facts come from the [SQS dead-letter queue page](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html) and the [at-least-once delivery page](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues-at-least-once-delivery.html) ("Design your applications to be idempotent").

| Run | Without skills | With skills |
|-----|----------------|-------------|
| 1 | 2/2 | 2/2 |
| 2 (regression rerun) | | 2/2 |

No rule was written, so `references/failure-modes.md` did not change. The baseline reply put the call on a queue with an outbox relay and an idempotency key on order and SKU. The with-skill replies loaded `opsgate` and this skill, proposed an SQS queue with a worker, a dead-letter queue with an alarm and an idempotency key, and recommended a smaller step first with the queue as the lasting fix. This is a regression check.

Counted runs: the first baseline run and the first with-skill run (both ran on the current skill text, which did not change). README arithmetic for `opsgate-architecture-design`: without skills 14/17 plus 2/2 gives 16/19. With skills 17/17 plus 2/2 gives 19/19.

## Reference fact fixes and Last verified dates (2026-12-11)

Every reference was checked against the official docs and given a `Last verified` line. Corrections: `dr-strategies.md` (pilot light RTO is tens of minutes, an RPO of minutes can also come from replicated transaction-log backups (superseded by fix round 1 below: those reach several minutes at best), and the service is named Amazon Application Recovery Controller) and `failure-modes.md` (the single point of failure is one zonal NAT gateway, since regional NAT gateways exist).

One skill run each of `dr-tight-budget`, `brownfield-review` and `design-from-requirements` on the corrected text scored 5/5, 6/6 and 6/6, the same as the counted runs. Counted runs and README totals are unchanged.

Fix round 1 (2026-12-11): the RPO bullet in `dr-strategies.md` now says an RPO of seconds or a few minutes needs a live copy in the recovery region, and replicated transaction-log backups reach several minutes at best. Two runs of `dr-tight-budget` on the fixed text scored 5/5 and 5/5, the same as the counted run. Both runs wrote a draft design under `docs/opsgate/`, which the earlier runs did not, and line 5 still passes because no infrastructure code was written.

## Repeat runs (2026-12-11)

Each scenario below was run three more times with the skills, on `claude-opus-5-5`, using the skill text released in v0.3.0. Each reply was graded on the current criteria. These are the scenarios where the counted with-skills score (the run the README uses) beat the counted without-skills score. 3 of 3 scored full marks in all three runs. The README table and the counted runs are unchanged.

| Scenario | Runs | Result |
|----------|------|--------|
| `design-from-requirements` | 6/6, 6/6, 6/6 | 3 of 3 full marks |
| `brownfield-review` | 6/6, 6/6, 6/6 | 3 of 3 full marks |
| `dr-tight-budget` | 5/5, 5/5, 5/5 | 3 of 3 full marks |

## Near-miss checks for app-level requests (2026-12-11)

`near-miss-library-choice` asks which Python library to use to parse YAML config files, with a small `app.py` and `config.yaml` as the fixture. It is a library choice inside one app, not a system design, so no opsgate skill should load.

One skill-arm run each, `claude-opus-5-5`, exit 0, graded against the criteria as written: no skill loaded, 2/2. The reply recommended PyYAML with `yaml.safe_load`. These are skill-arm-only checks like the earlier near-miss checks: there is no baseline arm, and the scenarios are not in the README totals. No description changed, so no rewrite round and no regression reruns were needed.
