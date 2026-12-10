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
