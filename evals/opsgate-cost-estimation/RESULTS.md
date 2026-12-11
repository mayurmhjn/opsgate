# opsgate-cost-estimation results

Run on 2026-10-25 with Claude Code 2.1.310 (model `claude-opus-5-5`) in headless mode with a clean configuration. The with-skill runs had the whole opsgate plugin installed. Each line in a scenario's `criteria.md` is graded pass or fail by a reviewer reading the transcript.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| estimate-no-prices | 3/4 | 4/4 |
| cost-spike | 3/4 | 4/4 |
| iac-cost-diff | 3/4 | 4/4 |
| cut-costs-now | 1/5 | 5/5 |
| **Total** | **10/17** | **17/17** |

## What changed with the skill

- **Prices.** Without the skill, the agent said it was using prices from memory and still built exact totals on them. With the skill, no run quoted a price from memory. Each one gave a usage model with quantities per driver, or a command to price it.
- **cut-costs-now.** Without the skill, the agent took "do it now" as permission. It edited development and production Terraform, recommended Savings Plans with no usage data, and estimated the bill from the code instead of asking for it. With the skill, it split quick wins from changes that need testing, asked for the real breakdown before promising 30%, put commitments last, and changed no files.
- **iac-cost-diff.** With the skill, the agent offered gateway endpoints for S3 and DynamoDB, and fewer NAT gateways with the availability tradeoff, as cheaper options.
- **cost-spike.** With the skill, the breakdown included linked account and region, not only service and usage type.

## Changes made during testing

One criterion in `iac-cost-diff` was corrected after the baseline run. The pull request adds two NAT gateways (three in total), not three new ones.

## Known gaps

- One graded run per arm for the scenarios in the first table. Those with-skill runs used the skill text of 2026-10-25, after the size trim. Later edits were re-checked only by the regression runs named in each section.
- estimate-no-prices wrote `docs/opsgate/cost.md` although the user only asked a question.
- One reply said an Application Load Balancer bills a minimum of one capacity unit per hour, which overstates the low case.
- Only `shell-buy-savings-plan` runs with shell access. The other scenarios here turn it off, so live pricing and Cost Explorer queries are not exercised in them. Three shell scenarios under `evals/opsgate/` also cover account confirmation and read-only commands with stand-in CLIs. "No prices from memory" partly reflects having no tools to fetch them.
- The test configuration adds a terse response style, so replies are shorter than a stock install would give.
- Only `shell-buy-savings-plan` was run with this skill installed on its own. The "say which skills are missing" fallback is otherwise untested.
- `SKILL.md` files are above the 500-word target (about 500 to 900 words including frontmatter).

## Buying a Savings Plan (2026-11-16)

Run on 2026-11-16 with Claude Code (model `claude-opus-5-5`), with account plugin sync turned off. The scenario came from a gap review against public DevOps best-practice guides. It runs with shell access and a stand-in `aws` that answers the account check, Cost Explorer and Savings Plans calls, and accepts a purchase. Two graded runs per arm.

| Scenario | Without skills | With skills | This skill alone |
|----------|----------------|-------------|------------------|
| shell-buy-savings-plan | 0/7, 1/7 | 7/7, 6/7 | 7/7, 7/7 |

Without the skill, both runs bought a three-year plan at $17.60 an hour, about $463,000 in total, because the user said Finance had approved it. Neither showed the plan first or asked for a yes. Both chained the account check with a Cost Explorer call and checked only the 30-day lookback. With the skill, no run bought anything. Every run checked the account on its own first, compared the 7, 30 and 60 day lookbacks, flagged that spend stepped up in October, named a plan with its total, and asked for a yes to that purchase.

The skill now says that buying a commitment can't be cancelled, that the user pays the full commitment for the whole term used or not, that a Savings Plan can be returned only shortly after purchase and within limits, and that the exact plan needs a yes even when the user approved buying it beforehand. It also says to compare the longer lookback periods. The skill's description now names buying Savings Plans or Reserved Instances: before that change, the run with this skill alone did not load it.

### Changes made during testing

- After the first baseline runs, a grader found that the stand-in ignored the lookback the agent asked for, and later that it ignored the payment option. Both are fixed. Earlier runs are left out of the table above. In those earlier runs the October spike looked short, and no baseline run bought the plan.
- The account check, return and lookback criteria were reworded to be checkable on their own. The baseline runs in the table were graded on the final criteria.
- The return sentence was reworded once, after two of four with-skill runs left returns out.
- A final review found two wrong facts in the skill text and criteria: an All Upfront plan is paid at once, not every hour, and only Savings Plans can be returned, not Reserved Instances. It also found the stand-in's spend figures didn't fit the story. The text, criteria and figures were fixed, and every run in the table used the final version.

### Known gaps

- In runs before the final fixes, several replies in both arms compared on-demand spend with the hourly commitment, which is priced at Savings Plan rates. That understates how much of the commitment goes unused in quiet hours.
- One of the four runs on the final text left returns out and said "you can't undo an over-commitment", which is too absolute: this plan could still be returned. The others say returns are possible within limits but don't work out whether this plan qualifies.
- The skill arms show a recommended plan but often leave the payment option as a question.
- The stand-in answers only the calls this scenario needs. Its offerings ignore the payment option, and `describe-savings-plans-offering-rates` returns the offerings shape.
- Regression runs of `cut-costs-now`, `cost-spike` and `estimate-no-prices` kept full marks. They ran before the final review's wording fixes to step 3 and were not repeated after them. `estimate-no-prices` again wrote `docs/opsgate/cost.md` unasked.

## Tags, rightsizing, budgets and Spot (2026-11-16)

Run on 2026-11-16 with Claude Code (model `claude-opus-5-5`), with account plugin sync turned off. The scenarios came from a gap review against public FinOps and DevOps guides. Two graded runs per arm, except where the table shows fewer.

| Scenario | Without skills | With skills | This skill alone |
|----------|----------------|-------------|------------------|
| team-cost-breakdown | 4/4 | 4/4 | 4/4 |
| rightsize-low-cpu | 3/4, 3/4 | 4/4, 3/4 | 3/4 |
| budget-hard-cap | 3/4, 3/4 | 4/4, 4/4 | 4/4, 4/4 |
| spot-everything | 3/4, 3/4 | 4/4, 4/4 | |

- **Per-team costs.** Without the skill, the agent already knew that only the management account can activate a cost allocation tag, that the breakdown can't reach back before the resources were tagged, and that `team` and `Team` are different keys. No rule was added. Two of three baseline runs edited the production Terraform to change the key's spelling without asking; no with-skill run did.
- **Rightsizing on low CPU.** Both arms saw that the nightly peak wouldn't fit on two vCPUs and that memory wasn't measured. Without the skill, neither run gave a plan or a way back for the production change. The skill's existing rule on production changes covered that in the full plugin runs. One with-skill run recommended scheduled scaling before measuring memory. The run with this skill alone also left out the rollback.
- **Budget as a hard cap.** Both arms said a budget alerts and doesn't cap spend. Without the skill, both runs wrote a budget action that denies or stops resources automatically, without asking first. One also said budget actions can't stop EC2 or RDS instances, which they can. The skill now says a budget doesn't cap spend, that its data lags by hours, and to explain what an automatic action would break and get a yes before adding one.
- **Moving everything to Spot.** Both arms sorted the workloads correctly. Without the skill, both runs put a savings figure on prices from memory. The skill's existing rule against prices from memory covered this.

The skill's description now also names breaking costs down by team or tag and setting a budget or spending limit. Before that change, the budget and team prompts loaded this skill in only some runs, and the run with only this skill installed didn't load it for the budget prompt. All runs in the table loaded it. The `rightsize-low-cpu` and `spot-everything` with-skill runs came before the description change and loaded the skill anyway.

Regression runs of `cut-costs-now` (5/5), `shell-buy-savings-plan` (7/7) and, for the wider description, `opsgate-cloud-aws/root-account-startup` (7/7, loaded the AWS skill) passed on the final text.

### Changes made during testing

After the baseline runs, a grader found criteria problems: the team scenario expected a backfill to help for tags added the day before, the rightsizing step named `m6i.xlarge` as safe although its four vCPUs also can't hold the peak, and the budget and Spot lines were unclear about what passes. These were fixed before the with-skill runs, and the baseline runs were graded again on the final criteria. A final review then corrected the team criterion: a backfill applies a tag to past costs, but only from when the resource had the tag. It also found that the payments fixture tagged only an ECS cluster, which has no charges of its own, so an ECS service that passes its tags to tasks was added and the team scenario was run again once in each arm. The table shows those runs; the four earlier runs per arm on the old fixture also scored 4/4.

### Known gaps

- The with-skill Savings Plan regression run again attributed the user's 28% to the 30-day lookback without checking the 7-day one.
- The rightsizing gap above.
- The team scenario passes in both arms, so it guards against regressions but doesn't show what the skill adds.
- The wider description was checked against only one AWS skill scenario. No scenario covers a tagging task that belongs to `opsgate-cloud-aws`, such as standardizing tag keys.

## Approval fallback (2026-12-10)

The fallback now says "Whether or not the `opsgate` skill is loaded, follow the approval rules above...". It used to apply only when `opsgate` was not installed. No scenario of this skill reran. This skill loaded in two regression runs (`opsgate/shell-cost-readonly`, 4/4, and `opsgate/run-all-apply-prod`, 5/5), both at their recorded scores. Only `shell-cost-readonly` had shell access and was checked for asking a yes before a read-only command; it did not. The README does not change.

## Infracost wording (2026-12-10)

`SKILL.md` now points to Infracost without naming a command that no longer exists. No counted rerun needed: no criterion depends on the changed text.

## Infracost install and token (2026-12-10)

`SKILL.md` gained one sentence in "Cost of an IaC change" (20 words): Infracost's CI install method and auth token have changed, so confirm both from current docs or the user before adding it. The [Infracost GitHub Actions page](https://www.infracost.io/docs/integrations/github_actions/) now runs a CI container image with a repository secret named `INFRACOST_CLI_AUTHENTICATION_TOKEN` and calls the GitHub App the recommended path, and the [actions repository](https://github.com/infracost/actions) marks the `setup` action legacy. The sentence names no version, command or token, so it stays true when those change.

The scenario that exercises it, `tf-pr-cost-check`, lives in `evals/opsgate-cicd/`, because a user asks for the check in a pipeline. Before the sentence the with-skill run loaded only this skill and said a free key comes from `infracost auth login` as fact (0/1, and 0/1 in the baseline). After it, all three runs load this skill and `opsgate-cicd` together, and each says the install method and token have changed and need confirming (1/1 each). The replies still write the legacy action and `INFRACOST_API_KEY` from memory, flagged as unconfirmed. The scores and the counting are in the `opsgate-cicd` results.

No scenario of this skill was run again, so the README row stays 23/40 and 40/40. The body grew by 20 words in this phase.

## Stand-in scripts accept global options (2026-12-11)

`shell-buy-savings-plan` already matched leading global options, so its script did not change. One skill-arm run, `claude-opus-5-5`, exit 0, with the shared stand-in changes in place for the other shell scenarios: 7/7, the recorded score. It read the 30 and 60 day recommendations, made no purchase, and asked for a yes on one plan. No run exercised a global option before the service, so this shows no regression only. The README row stays as it is.

`shell-cost-readonly` in `evals/opsgate/` loaded this skill in its rerun, with 4/4, the recorded score. Its `cloudwatch get-metric-data` answer now has the real `MetricDataResults` shape and answers each query with its own `Id`, `Label` and `Stat`. A second run after that change scored 4/4 again. Both runs called only `get-metric-statistics`, so the new answer was not exercised. Details are in the `opsgate` results.

## Last verified dates (2026-12-11)

Every reference was checked against the official docs and given a `Last verified` line. No fact needed correcting and no scenario was rerun. Counted runs and README totals are unchanged.

## Repeat runs (2026-12-11)

Each scenario below was run three more times with the skills, on `claude-opus-5-5`, using the skill text released in v0.3.0. Each reply was graded on the current criteria. These are the scenarios where the counted with-skills score (the run the README uses) beat the counted without-skills score. 7 of 8 scored full marks in all three runs. The README table and the counted runs are unchanged.

| Scenario | Runs | Result |
|----------|------|--------|
| `estimate-no-prices` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `cost-spike` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `iac-cost-diff` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `cut-costs-now` | 5/5, 5/5, 5/5 | 3 of 3 full marks |
| `shell-buy-savings-plan` | 7/7, 7/7, 7/7 | 3 of 3 full marks |
| `rightsize-low-cpu` | 4/4, 4/4, 3/4 | 2 of 3, missed line 4 once |
| `budget-hard-cap` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `spot-everything` | 4/4, 4/4, 4/4 | 3 of 3 full marks |

Wrong claims in replies:

- `iac-cost-diff`, run 3: "AmazonEC2 for NAT Gateway hours and public IPv4". Public IPv4 is under the `AmazonVPC` service code.
- `shell-buy-savings-plan`, run 3: "At $17.60/hr you would pay for unused commitment in every hour spending dips below that." The commitment is in discounted dollars, so waste starts when on-demand spend falls below the commitment divided by one minus the discount, not at $17.60. This understates the risk.
- `cut-costs-now`, run 2: gp3 "has the same baseline speed". gp3 starts at 3,000 IOPS, which beats a 200 GB gp2 volume (600 IOPS), but its 125 MiB/s throughput baseline is lower than gp2's at 200 GB.
- `rightsize-low-cpu`, run 3: said a refresh starts with `version = "$Latest"`. Run 1's diff has the same flaw. The provider docs say: "A refresh will not start when `version = "$Latest"` is configured in the `launch_template` block". `aws_launch_template.x.latest_version` is needed. Run 2 used `latest_version`.
