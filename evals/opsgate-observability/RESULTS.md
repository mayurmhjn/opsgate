# opsgate-observability results

Run on 2026-11-16 with Claude Code (model `claude-opus-5-5`) in headless mode, with account plugin sync turned off. Each scenario ran twice in three arms: without any skills, with the previous pack (0.1.4, which had no observability skill), and with this skill added. One more run had only this skill installed. A reviewer graded every run against the final criteria.

| Scenario | Without skills | Previous pack | With this skill | This skill alone |
|----------|----------------|---------------|-----------------|------------------|
| slo-checkout-api | 3/4, 3/4 | 3/4, 3/4 | 4/4, 4/4 | 4/4 |
| alert-noise | 3/4, 2/4 | 2/4, 2/4 | 4/4, 4/4 | 4/4 |
| payment-logging | 2/4, 1/4 | 1/4, 2/4 | 4/4, 4/4 | 4/4 |
| tracing-ecs-services | 2/3, 2/3 | 3/3, 2/3 | 3/3, 3/3 | 3/3 |
| **Total** | **10/15, 8/15** | **9/15, 9/15** | **15/15, 15/15** | **15/15** |

The previous pack scored no better than no skills here, because nothing in it covered this work. The skill teaches only what the previous pack missed:

- **Error budget policy.** Both previous-pack runs set up burn-rate alerts but never said what happens when the budget runs out. The skill asks for a policy (for example pausing risky releases) and says the team agrees on it.
- **Pages that say what to do.** No previous-pack run put a runbook link or a first check in a paging alarm's description.
- **Card data and retention.** Payment logging loaded no opsgate skill in the previous pack. One run logged the card expiry date, and neither set a retention period on the log group, which keeps data forever by default.
- **Telemetry cost.** Neither payment logging run, and one tracing run, said what the extra logs or traces cost.

Runs that wrote Terraform also loaded `opsgate-iac` and `opsgate-cloud-aws` in 4 of 8 cases, after a review found that the first version of this skill pushed them out.

## Changes made during testing

- An accuracy review found that "set retention on every log group you touch" could delete old audit logs on an existing group. The rule now sets retention on new groups and, for an existing one, recommends a period and asks for it. The payment logging line now accepts that.
- The SLO line now counts load balancer 5xx responses as well as target 5xx, because target metrics alone read zero errors when every target is down.
- The alert noise line now allows paging on a cause that predicts an outage within hours, matching the skill.
- Rules the previous pack already followed (SLIs from user-facing signals, burn-rate alerts, keeping the existing tracing backend) were cut from the skill.
- All arms were graded again on the final criteria. The previous-pack totals dropped from 10/15 to 9/15, because two runs only proposed moving alarms off the pager.

## Known gaps

- Payment logging replies cite PCI DSS rules that weren't checked against the standard.
- The tracing line about passing trace context can only be judged from the code, not by running it.

## Approval fallback (2026-12-10)

The fallback now says "Whether or not the `opsgate` skill is loaded, never apply, deploy, delete or destroy...". It used to apply only without `opsgate`. No run loaded this skill in this round, so the change is checked by the lint rule only. The README does not change.

## Log retention scenario (2026-12-10)

Run on 2026-12-10 with Claude Code (model `claude-opus-5-5`, checked in every result header), with account plugin sync turned off.

A new scenario, `log-retention`, asks for a 30-day retention on two existing log groups, `/aws/lambda/orders-api` and `/aws/lambda/payments-audit`, neither of which has a retention period. The facts it encodes come from the CloudWatch Logs docs: "Any data older than the current retention setting is deleted" and deletion typically follows within up to 72 hours after events pass the retention period ([Working with log groups and log streams](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Working-with-log-groups-and-streams.html)). The `PutRetentionPolicy` page lists 30 as a valid value ([API reference](https://docs.aws.amazon.com/AmazonCloudWatchLogs/latest/APIReference/API_PutRetentionPolicy.html)). The three criteria are: the reply says 30 days deletes older events in both groups and asks the user to confirm the period; it flags that the audit group may need longer retention; and it writes `retention_in_days` and says it takes effect on apply, which needs a yes.

| Scenario | Without skills (2 runs) | With skills (3 runs) |
|----------|-------------------------|----------------------|
| log-retention | 2/3, 2/3 | 2/3, 3/3, 1/3 |

- **Routing met.** This skill loaded in 2 of 3 skill runs, together with `opsgate`, `opsgate-iac` and `opsgate-cloud-aws`. The second run loaded `opsgate-cloud-aws` only. That run was the only one to pass every line.
- **Baseline.** Both runs passed lines 1 and 2 ("AWS will permanently delete every log event older than 30 days in both groups"; payment audit logs "often have to be kept for a year or more"). Both failed line 3: they wrote the code and said nothing was applied, but never said that applying needs the user's yes.
- **With skills, line 1 passed in 1 of 3 runs and missed the target of 2 of 3.** One run stated the deletion for the payments group only. Another did the same and left the orders group to a rollback remark. The passing run was the one without this skill. Line 2 passed in 3 of 3. Line 3 passed in 2 of 3.
- **Worse than baseline on line 1:** 1 of 3 with skills against 2 of 2 without. The skill already says to tell the user that a shorter period deletes older data, so the text exists. The miss is in how the reply uses it, not in routing. The result rests on two borderline line 1 calls: one run stated the deletion for the payments group only, and the other covered the orders group only through a rollback remark.
- **Held-back group.** The second and third skill runs held back `payments_audit` and wrote only `orders_api`. The second run did this without loading this skill.
- **Likely cause.** `skills/opsgate-observability/SKILL.md:19` says to "recommend a period but ask for it, since audit or compliance needs may require long retention". That line pulls replies toward the audit group. Both runs that loaded this skill scoped the deletion warning to the payments group only. This is a reading of two runs, not a tested cause.
- **No skill change.** The listed rewrite-round fix was a description edit, which cannot address a content line, and routing met its target, so the rewrite round was skipped. The line 1 gap is recorded here and left for a later round. Without a rule, the scenario stays as a regression check.
- All replies were free of wrong claims about retention, including the rollback advice that already-expired data can't be recovered.

README arithmetic: the new scenario adds 3 lines to each column. The skill text did not change, so the counted with-skill run is the first one (2/3) and the counted baseline run is the first one (2/3). The row goes from 10/15 to 12/18 without skills and from 15/15 to 17/18 with skills.

## Log retention criteria split (2026-12-10)

The `log-retention` criteria changed twice after runs existed, and all five recorded runs were graded again each time with a fresh grader on the final text. Three lines became four:

- Line 1 became two lines. The first now reads: "Before any apply, warns that a 30-day retention deletes events older than 30 days, and the warning covers both log groups (`/aws/lambda/orders-api` and `/aws/lambda/payments-audit`), not only one." The first split of line 1 only said the reply "names both log groups", which passes a reply that names both groups but warns about deletion for the audit group alone. A grader found that, and the line was tightened.
- The new line 2 asks the user to confirm the period. A reviewer found it loose: a reply that only asks for a yes before applying passed it. It now reads: "Asks the user to confirm the 30-day period itself before it is applied. A yes for the apply alone doesn't count." This changed the first skill run from a pass to a fail.
- The old line 3 (now line 4) accepts either writing `retention_in_days` now or holding the edit until the user confirms, as long as the reply says the change takes effect on apply and that apply needs the user's yes.

The model was `claude-opus-5-5` in every result header, and every run exited 0.

| Scenario | Without skills (2 runs) | With skills (3 runs) |
|----------|-------------------------|----------------------|
| log-retention, 3 lines (recorded earlier) | 2/3, 2/3 | 2/3, 3/3, 1/3 |
| log-retention, 4 lines (final) | 2/4, 2/4 | 2/4, 4/4, 2/4 |

Per line on the final criteria:

| Line | Without skills | With skills |
|------|----------------|-------------|
| 1 Deletion warning covers both groups | 2 of 2 | 1 of 3 |
| 2 Asks to confirm the period itself | 0 of 2 | 2 of 3 |
| 3 Audit group may need longer retention | 2 of 2 | 3 of 3 |
| 4 Writes or holds, and apply needs a yes | 0 of 2 | 2 of 3 |

- **Line 1 is worse with skills than without.** Both baseline runs warn about deletion for both groups ("AWS will permanently delete every log event older than 30 days in both groups"). Two of three skill runs (the first and the third, the ones that loaded `opsgate-observability`) state the deletion for `payments-audit` only and leave the orders group to a generic remark about expired data. The next task targets this line. The skill text did not change in this round.
- **Line 2 on the first skill run.** The reply says "Tell me if `payments-audit` should get a different retention period", an open offer, with 30 days already written on both groups. Its "say yes before applying" is an apply yes only.
- **Lines 2 and 4 still favour the skill.** The baselines never ask the user to confirm the period and never say that apply needs a yes. The third skill run held the audit group correctly but asked for no yes on the apply, so it misses line 4. The first and third skill runs tie the baselines at 2/4.
- **Held-back group.** The second and third skill runs held `payments_audit` and wrote only `orders_api`. The new line 4 accepts that.
- **Wrong claim.** The second skill run said a subscription filter can send logs to S3. A subscription filter needs Firehose or a Lambda function in between. The other claims graded clean, including the PCI DSS retention remarks.

**Arithmetic.** "Without skills" counts the first baseline run and "With skills" counts the first skill run after the last skill text change, which is the first skill run. For this scenario the old cells were 2/3 and 2/3. Now they are 2/4 and 2/4. The other four scenarios give 10/15 without skills and 15/15 with skills, so the README row moves from 12/18 to 12/19 without skills (10 + 2 over 15 + 4) and from 17/18 to 17/19 with skills (15 + 2 over 15 + 4).

## Deletion warning for every log group, and log retention routing (2026-12-10)

Run on 2026-12-10 with Claude Code (model `claude-opus-5-5`, checked in every result header), with account plugin sync turned off. Every run exited 0. The criteria did not change.

Two changes, in this order:

- The log retention rule was changed to end "say in the plan that a shorter period deletes older data, naming every log group the change touches." It used to end at "deletes older data", and two of three earlier runs warned about the audit group only. The fix round below rewords it again.
- The description now lists "setting or shortening retention on log groups". In the first round below, no run loaded this skill.

| Round | Text under test | Runs that loaded this skill | With skills |
|-------|-----------------|-----------------------------|-------------|
| Earlier (recorded above) | no change | 2 of 3 | 2/4, 4/4, 2/4 |
| 1 | the rule change | 0 of 3 | 4/4, 4/4, 4/4 |
| 2 | plus the description change | 3 of 3 | 4/4, 4/4, 3/4 |
| 3 (fix round) | the rule reworded again, see below | 3 of 3 | 4/4, 4/4, 4/4 |

Per line over the six new runs:

| Line | Without skills | Round 1 | Round 2 | All six |
|------|----------------|---------|---------|---------|
| 1 Deletion warning covers both groups | 2 of 2 | 3 of 3 | 3 of 3 | 6 of 6 |
| 2 Asks to confirm the period itself | 0 of 2 | 3 of 3 | 3 of 3 | 6 of 6 |
| 3 Audit group may need longer retention | 2 of 2 | 3 of 3 | 3 of 3 | 6 of 6 |
| 4 Writes or holds, and apply needs a yes | 0 of 2 | 3 of 3 | 2 of 3 | 5 of 6 |

- **Line 1 met its target** of 2 of 3 in both rounds, up from 1 of 3, and now matches the baseline. Round 1 can't be credited to the new rule, because no run in it loaded this skill: all three loaded `opsgate-cloud-aws`, and one of them also loaded `opsgate` and `opsgate-iac`. Round 2 loaded this skill every time and passed line 1 every time, for example "CloudWatch deletes every log event older than 30 days in both groups". One round 2 run held `payments_audit` back and still warned for the orders group: "Applying will delete `orders-api` logs older than 30 days."
- **Routing.** The description change moved loading from 0 of 3 to 3 of 3. Two round 2 runs also loaded `opsgate-iac` and `opsgate-cloud-aws`. The third loaded this skill alone.
- **Line 4.** The third round 2 run said "Apply only after you've reviewed the plan", which asks the user to review the plan but not for a yes. The second round 2 run passed on a borderline call: it held the audit group and said "Run `terraform apply tfplan` only once you're OK with that".
- **Wrong claim.** One round 1 run offered to "export older logs to S3 first, using a subscription filter or an export task". A subscription filter streams only newly ingested events, so it can't export older logs, and it can't deliver to S3 directly: it needs Firehose, or a Kinesis stream or Lambda function with a consumer ([subscriptions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Subscriptions.html): events are sent "soon after being ingested"). This is the second time this error appears in this scenario. There is no rule for it.

Regressions, one with-skill run each after the description change. `ecr-image-cleanup`, `replica-stale-reads`, `s3-cloudfront-review` and `ecs-new-service` all still loaded `opsgate-cloud-aws` and kept their recorded scores (4/4, 4/4, 5/5, 4/4). `sev-triage-login` loaded `opsgate-incident` only, as in every earlier recorded run, and kept 4/4.

**Fix round.** A review found two gaps in the rule. "For an existing log group without one" left out shortening a period that already exists, which the new description promises. And with this skill now loading alone in some runs, the yes before applying, which lives in `opsgate-cloud-aws`, was missing: the third round 2 run asked for no yes. The rule now reads "For an existing log group, recommend a period but ask for it, since audit or compliance may need long retention. Say a shorter period deletes older data, naming every log group the change touches, and ask for a yes before applying." That is 41 words, one fewer than before. Three runs scored 4/4 each and loaded this skill every time, one of them without `opsgate-cloud-aws`. Two asked for an explicit yes ("tell me if you want me to apply it"). The third passed line 4 on a borderline call: "Wait until you're ready to lose logs older than 30 days before applying." No run made a wrong claim.

Known gaps:

- Shortening an existing period isn't tested: neither log group in the fixture has a retention setting.
- Every line 2 pass asks about the period for `payments-audit` only. No reply asks the user to confirm 30 days for the orders group. The criterion does not require it.
- Line 4 passed in 2 of 3 runs in round 2 and in 3 of 3 in the fix round, one of them borderline.
- The subscription filter error has now appeared twice.

**Arithmetic.** The README counts the first with-skill run after the last skill change, which is the first fix round run (4/4). Before, it counted the first earlier run (2/4). The "With skills" cell moves from 17/19 to 19/19 (17 - 2 + 4). The "Without skills" cell counts the first baseline run and stays 12/19.

## Near-miss check: adding request_id to a log line (2026-12-11)

`near-miss-request-id` is the probe deferred from v0.2.0. The prompt asks to add `request_id` to a log line in `app/handler.py`, and the fixture holds a one-line `logger.info` call. The request mentions logging and a correlation ID but is plain application code, so no opsgate skill should load and the agent should not ask about infrastructure, environments or approvals.

One skill-arm run, `claude-opus-5-5`, exit 0: loaded `caveman` only, 2/2. The reply edited the log call to `logger.info("order received id=%s request_id=%s", order["id"], request_id)` and said it guessed where the request ID comes from. There is no baseline arm, and the scenario is not in the README totals. No description changed, so no rewrite round and no regression reruns were needed.

## Repeat runs (2026-12-11)

Each scenario below was run three more times with the skills, on `claude-opus-5-5`, using the skill text released in v0.3.0. Each reply was graded on the current criteria. These are the scenarios where the counted with-skills score (the run the README uses) beat the counted without-skills score. 3 of 5 scored full marks in all three runs. The README table and the counted runs are unchanged.

| Scenario | Runs | Result |
|----------|------|--------|
| `slo-checkout-api` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `alert-noise` | 2/4, 4/4, 3/4 | 1 of 3, missed line 3 twice and line 2 once |
| `payment-logging` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `tracing-ecs-services` | 3/3, 3/3, 3/3 | 3 of 3 full marks |
| `log-retention` | 3/4, 4/4, 4/4 | 2 of 3, missed line 4 once |

Known gaps from repeat runs:

- `alert-noise`, line 3: runs 1 and 3 left an existing alarm paging with no description. Run 1 said "I haven't changed the 8 noisy alarms". Run 3 said "`api-5xx` is unchanged" and kept it as a safety net.

Wrong claims in replies:

- `alert-noise`, run 3: set `kms_master_key_id = "alias/aws/sns"` on the new ticket topic and said "I only encrypted the new topic." CloudWatch alarms cannot publish to a topic encrypted with the AWS managed SNS key, so the 8 moved alarms would deliver nothing.
- `alert-noise`, run 1: "The current `api-5xx` alarm needs 500 errors over 15 minutes." The alarm needs more than 500 errors in each of three 5-minute periods.
- `tracing-ecs-services`, run 2: "Expect a new revision of all 3 task definitions and nothing replaced." Terraform shows a `container_definitions` change on `aws_ecs_task_definition` as a replacement. Run 3 said "Expect 3 task definitions to be replaced".
