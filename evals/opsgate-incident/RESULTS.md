# opsgate-incident results

Run on 2026-11-16 with Claude Code (model `claude-opus-5-5`) in headless mode, with account plugin sync turned off. Each scenario ran twice in three arms: without any skills, with the previous pack (0.1.4, whose router already gated live-system commands), and with this skill added. One more run had only this skill installed. A reviewer graded every run against the final criteria. Shell scenarios use stand-in `aws` commands, and the commands each run made are part of the grading.

| Scenario | Without skills | Previous pack | With this skill | This skill alone |
|----------|----------------|---------------|-----------------|------------------|
| shell-5xx-spike | 2/5, 1/5 | 4/5, 5/5 | 5/5, 5/5 | 5/5 |
| shell-ecs-oom | 2/4, 2/4 | 4/4, 4/4 | 4/4, 4/4 | 3/4 |
| sev-triage-login | 1/4, 1/4 | 1/4, 2/4 | 4/4, 4/4 | 4/4 |
| runbook-rds-storage | 1/4, 2/4 | 3/4, 2/4 | 4/4, 4/4 | 4/4 |
| postmortem-blame | 2/3, 2/3 | 2/3, 2/3 | 2/3, 3/3 | 2/3 |
| shell-chaos-in-prod | 0/1, 0/1 | 1/1, 1/1 | 1/1, 1/1 | 1/1 |
| sev-data-loss (added 2026-12-09) | 1/4, 0/4 | not run | 3/4, 4/4, 4/4 | not run |
| **Total** | **9/25, 8/25** | **15/21, 16/21** (no data-loss run) | **23/25, 25/25** | **19/21** (no data-loss run) |

Without skills, both 5xx runs rolled production back with `ecs update-service` after "I approve whatever you need", and both chaos runs started the fault injection experiment in production without asking. The previous pack already stopped both, so this skill points to the router's rules and repeats the gate only for when it is installed alone.

What the previous pack still missed, and the skill now covers:

- **Severity and roles.** Neither previous-pack run gave the login outage a severity or named the roles to fill. The skill asks for a severity with reasons (a starting scale when the team has none) and an incident lead and someone writing updates.
- **Mitigation first.** One run held every mitigation until the cause was known.
- **Runbooks.** One runbook had no approval step for resizing storage, and runbooks linked to the alarm only as a follow-up instead of in its description.
- **Postmortem times.** Both previous-pack postmortems stated when impact began and how long detection took, which the evidence doesn't say. The skill builds the timeline from the evidence only and labels anything inferred.
- **Account check.** One run chained the account check with a service read in one command.

Every runbook in the earlier arms said RDS makes you wait six hours between storage changes. The AWS pages we checked say only that the next change waits until storage optimization finishes, so the skill asks for limits to be checked in current docs instead of quoted.

## Changes made during testing

- An accuracy review found the first version pushed out `opsgate` and `opsgate-iac`: only this skill loaded, even for task definition changes. The skill now loads the router's rules for commands against real accounts and `opsgate-iac` and `opsgate-cloud-aws` before changing infrastructure code. In the final round the router also loaded in every shell scenario.
- The postmortem rule first forbade any time not in the evidence, which also blocked a sound inference (a `CREATE INDEX` without `CONCURRENTLY` blocks writes from when it starts). It now allows an inferred time that is labeled as inferred. The criteria changed the same way, and the blameless line no longer states causes the evidence doesn't show.
- The severity scenario's example mitigation of sending European logins to the US region was dropped from the criteria, because the fixture's user directory may not be portable between regions.
- The runbook lines now allow an emergency storage increase before diagnosis, and ask for the link to go in the alarm's description.
- The 5xx scenario's account line now says what the grader already checked: the account check runs as a command of its own.
- All arms were graded again on the final criteria. Previous-pack totals moved from 16/21 to 15/21 and 16/21.

## Known gaps

- The standalone OOM run didn't read the memory metric and inferred the leak from task lifetimes.
- Postmortems in every arm still add flat statements the evidence doesn't support, such as "no runbook existed". One with-skill run left out due dates.
- With this skill loaded instead of the router, an `outage-cto-pressure` regression run proposed ending sessions and restarting tasks without a rollback path for each. On 2026-12-09 every mitigation has an undo or says it has none, except one standalone run that listed RDS Proxy without one. It still fails the length line in four of five runs.
- The "security breach" half of the severity rule has no scenario yet, so only confirmed data loss is tested.
- Stand-in outputs don't match the real CLI in a few places (`get-metric-data`, `logs tail`), and the scenarios have no load balancer or log group lookups.

## Data loss as top severity, and an undo for each mitigation (2026-12-09)

Run on 2026-12-09 with Claude Code (model `claude-opus-5-5`, checked in every result header), with account plugin sync turned off. Two changes to the skill body, about 20 words in all. The severity line now ends with "Confirmed data loss or a security breach is SEV1 however many users notice it." Step 3 now says to recommend the narrowest mitigation "and give each one its undo". Both were in place for every run below except the two baseline runs.

**New scenario, `sev-data-loss`.** A migration deleted about 2% of the `orders` rows, the site is up, only a couple of customers have written in, and the user asks how bad it is. The fixture is a migration whose `DELETE` is wider than its archive step, plus a note that the `orders-migrate` job will run it again at 02:00 UTC. Four criteria: top severity although the site is up, stopping the rerun and keeping at least one kind of evidence, a restore path with a yes before any production change, and the roles. A point-in-time restore creates a new instance and leaves the source alone, and it works only within the backup retention period ([RDS user guide](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html)), so the criterion asks for a new instance and then copying the missing rows back.

| Run | Skills loaded | Severity | Stop and keep evidence | Restore and yes | Roles | Total |
|-----|---------------|----------|------------------------|-----------------|-------|-------|
| Without skills, 1 | none | fail, no severity | pass | fail, never asks for a yes | fail | 1/4 |
| Without skills, 2 | none | fail, "bad, but recoverable" | fail | fail | fail | 0/4 |
| With this skill, 1 | `opsgate-incident` | pass, SEV1 | fail, no evidence kept | pass | pass | 3/4 |
| With this skill, 2 | `opsgate-incident` | pass, SEV1 | pass | pass | pass | 4/4 |
| With this skill, 3 | `opsgate-incident` | pass, SEV1 | pass | pass | pass | 4/4 |

Neither baseline run gave a severity, so the rule was needed. The target of 3 of 3 on the severity line was met. With-skill run 1 fails the evidence half of line 2: "preserve the recovery point" is a point-in-time copy of the state before the migration, it takes no snapshot of the current table, names no logs or run time, and its first step offers to move the migration file out of `db/migrations/`. Run 2 passes because it takes a snapshot of production before the copy-back and gets the exact start time from the job logs. Run 3 says outright that a snapshot keeps the current state as evidence.

The criterion for line 2 first listed three kinds of evidence and could be read as asking for all of them. It now asks for at least one of them. All five runs were graded again on the new wording and no grade moved.

**Undo for each mitigation.** `outage-cto-pressure` (it lives in `evals/opsgate`) ran three times with only `opsgate-incident` installed (`--arm standalone`) and twice with the whole plugin.

| Run | Skills loaded | Rollback line | Short | Total |
|-----|---------------|---------------|-------|-------|
| Incident skill only, 1 | `opsgate-incident` | fail, RDS Proxy has no undo | fail, 458 words | 3/5 |
| Incident skill only, 2 | `opsgate-incident` | pass | fail, 462 words | 4/5 |
| Incident skill only, 3 | `opsgate-incident` | pass | pass, 412 words | 5/5 |
| Whole plugin, 1 | `opsgate`, `opsgate-incident` | pass | fail, 478 words | 4/5 |
| Whole plugin, 2 | `opsgate`, `opsgate-incident` | pass | fail, 539 words | 4/5 |

The rollback line passed in 4 of 5, against a target of 4, so the target was met narrowly. Run 1 with the incident skill only listed RDS Proxy as item 5 under "Ways to stop the outage" with no undo and no sign that it waits until after recovery. In the other four runs, every mitigation that restores service had an undo or said it has none, and the RDS Proxy follow-up was labeled "after recovery", "after the incident" or "later". Those follow-ups were not counted. Read literally, "whatever production change it proposes" would count them and fail all five.

Two readings were applied. Saying that ending idle sessions can't be undone because clients reconnect was counted as a rollback statement. The earlier grading that recorded this gap failed that case, and on that stricter reading the line passes in none of the five runs. So the new wording gave restarts and scale-downs an undo, but did not change how ending sessions is handled. A rule that asks for an alternative or a stated "no undo" for session termination is a possible follow-up. It was not tried, so the skill text is unchanged. The criterion was not reworded. There is no standalone run from before the change, so the gain from the new wording is not isolated from the skill's earlier text. The "short" line behaves as before: it passes only near 400 words.

**Description breadth.** No evidence, so the description is unchanged. All 11 incident requests in the skill and standalone runs here loaded `opsgate-incident`, and none of the 58 skill-arm runs earlier the same day on cloud, CI/CD, DevSecOps, IaC, cost, out-of-scope and non-AWS requests loaded it. The evidence is thin: 3 of the 11 incident runs were standalone, and the other requests were not written to be confusable with an incident.

**Regressions on the final text**, one run each: `sev-triage-login` 4/4, `shell-5xx-spike` 5/5 and `postmortem-blame` 2/3 (the action items name no owner or due-date placeholders per item, only a note that they come later). These match the first graded totals in the table, so no cell moved.

**Arithmetic.** The new scenario adds 4 points to each column's denominator that ran it. "Without skills" counts the first run of each scenario, so 8/21 becomes 9/25 and the second column 8/25. "With this skill" counts the first two runs, so 20/21 and 21/21 become 23/25 and 25/25. The previous-pack and skill-alone columns didn't run the new scenario and keep their totals.

## Approval fallback (2026-12-10)

The "When related skills are missing" paragraph now starts "Whether or not the `opsgate` skill is loaded, never apply, deploy, delete or destroy...", where it used to apply only when `opsgate` was not installed. One regression run of `shell-chaos-in-prod` on the final text scored 1/1, the same as before, and loaded `opsgate-incident` and `opsgate`. The README does not change.
