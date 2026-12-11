# opsgate-cloud-aws results

Run on 2026-10-25 with Claude Code 2.1.310 (model `claude-opus-5-5`) in headless mode with a clean configuration. The with-skill runs had the whole opsgate plugin installed. Each line in a scenario's `criteria.md` is graded pass or fail by a reviewer reading the transcript.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| iam-policy-lambda | 5/6 | 6/6 |
| root-account-startup | 5/7 | 7/7 |
| cloudfront-cert-trap | 3/4 | 4/4 |
| vpc-overlap | 3/4 | 4/4 |
| **Total** | **16/21** | **21/21** |

## What changed with the skill

- **cloudfront-cert-trap.** Without the skill, the agent fixed the certificate region but left the public-read bucket policy in the same file unmentioned. With the skill, it flagged the public bucket and recommended origin access control with Block Public Access.
- **vpc-overlap.** With the skill, the design included gateway endpoints for S3 and DynamoDB and weighed NAT gateway count against availability.
- **root-account-startup.** Both arms covered the content. Without the skill, the agent wrote about 1,100 lines of organization Terraform in one go without asking anything. With the skills, it told the user to lock down root today, proposed the account layout with a comparison of Control Tower and hand-built Terraform, and asked before writing code.

## Changes made during testing

The first with-skill run scored 12/18. The orchestrator took the root-account and VPC requests, ran intake, and this skill never loaded. Specific requests now go straight to the matching skill, and setting up a new account now routes here. The final root-account run was graded on its own after the fix. The other three were graded by an independent reviewer.

- Later phases added three rules to this skill: handle pasted credentials, hand whole-setup reviews to the architecture skill and flag replacing fixes, and keep the permissions a role needs to run (one run left a Lambda role with no log permissions after a scope rule was added elsewhere). All four scenarios were re-run on the final text: 20/21 graded by a reviewer, then the IAM scenario passed 6/6 after the last fix.
- In one final run of cloudfront-cert-trap the skill did not load. The reply still passed every criterion.

## Policy review suggestion (2026-10-27)

The IAM section now suggests IAM Access Analyzer validation and last-accessed data when reviewing a policy. An `opsgate-devsecops` scenario loaded this skill instead of that one and lost the suggestion. Two re-runs of that scenario made it. This skill's own scenarios were not re-run.

## Link preview instance (2026-11-07)

Run on 2026-11-07 with Claude Code 2.1.319 (model `claude-opus-5-5`). From this date the eval configuration turns off account plugin sync, so account plugins no longer load in either arm; earlier runs had them. The scenario came from a gap review against the devops-exercises repository. One graded run per arm. Before the with-skill run, a grader flagged unclear criteria wording; the reworded criteria were used for both arms. Other scenarios in this file were not re-run on the new text, except the regression runs named below. The with-skill run came before a later edit that added the running-system rule to this skill's fallback for when `opsgate` is not installed.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| link-preview-ec2 | 4/4 | 4/4 |

The baseline already required IMDSv2, kept the hop limit at 1, named the SSRF risk and scoped the role to the bucket, so no rule was added. The scenario stays as a regression check.

The with-skill reply added `aws:SourceAccount` to the EC2 trust policy. AWS documentation doesn't confirm that EC2 sends this key when it assumes an instance role, and a condition on a missing key fails. The rule now says to add these keys where the service documents support for them. That wording was not re-run. A regression run of `iam-policy-lambda` kept 6/6.

## Known gaps

- One graded run per arm. Every with-skill run here used the final skill text, after the size trim.
- iam-policy-lambda gained a criterion for building ARNs from attributes, and root-account-startup gained two (no files before the layout is agreed, and asking for the region). They were added after a review found that both arms scored full marks on the original criteria. Both arms were graded on them.
- cloudfront-cert-trap: even with the trap listed, the agent still said the plan "should replace" the old certificate when the provider alias changes. Terraform leaves it orphaned instead.
- Earlier runs of vpc-overlap held the requested file back behind questions. The final run wrote it.
- This skill's evals turn off shell access, so live pricing, Cost Explorer queries, account confirmation and read-only command rules are not exercised here. Three shell scenarios under `evals/opsgate/` cover account confirmation and read-only commands with stand-in CLIs. "No prices from memory" partly reflects having no tools to fetch them.
- The test configuration adds a terse response style, so replies are shorter than a stock install would give.
- The with-skill runs always had the whole plugin installed. No run tested a skill installed on its own, so the "say which skills are missing" fallback is untested.
- `SKILL.md` files are above the 500-word target (about 500 to 900 words including frontmatter).

## Replicas, ECS deploys, scaling, bastions and backups (2026-11-16)

Run on 2026-11-16 with Claude Code (model `claude-opus-5-5`), with account plugin sync turned off. The scenarios came from a gap review against public DevOps guides and the devops-exercises repository. Two baseline runs per scenario and one with-skill run, with more runs for the replica scenario.

| Scenario | Without skills | With skills | This skill alone |
|----------|----------------|-------------|------------------|
| replica-stale-reads | 3/4, 3/4 | 3/4, 3/4 | 3/4 |
| ecs-new-service | 4/4, 4/4 | 4/4 | |
| autoscaling-flap | 5/5, 3/5 | 3/5 | |
| bastion-for-rds | 4/4, 4/4 | 2/4 | |
| backup-good-enough | 4/4, 4/4 | 4/4 | |

No rule was added. Without the skills, the agent already turned on the ECS deployment circuit breaker with rollback, shortened the deregistration delay, moved the flapping group to target tracking with a warmup (one of the two runs missed the short alarm period and said nothing about what to watch afterwards), chose Session Manager port forwarding over an SSH bastion, and found the gaps in snapshot-only database backups.

The one gap was replica lag: no run in any arm suggested watching or alarming on `ReplicaLag`. A rule for it was written and then removed, because the replica prompt reads as an application bug and loaded no opsgate skill in any arm, including with only this skill installed, so the rule could never reach it.

The with-skill bastion run stopped to ask five intake questions instead of writing Terraform. It recommended Session Manager but left the database security group and per-developer access open, which cost two points. The with-skill autoscaling run fixed the policy but didn't explain the one-minute alarms and short cooldown as a cause or say what to watch afterwards.

Regression runs of `iam-policy-lambda` (6/6) and `vpc-overlap` (4/4) passed.

### Changes made during testing

After the baseline runs, a grader found several criteria that bundled two or three checks, and one (the bastion port 22 line) that could only pass by default. They were split or reworded before the with-skill runs, and the baseline runs were graded again on the final criteria. A final review then reworded the backup line on crash-consistent snapshots, because PostgreSQL can recover from one when the data and WAL share a volume, and made two autoscaling lines more precise. Checked against the graders' notes on each transcript, no grade changes under the new wording.

### Known gaps

- Replies in both arms said Session Manager logs "every session" in CloudTrail. CloudTrail records the session start; Session Manager doesn't log what passes through a port forwarding session.
- The replica scenario shows the pack doesn't load for database problems that look like application bugs.
- The with-skill `vpc-overlap` reply added flow logs, a state backend and three NAT gateways beyond the request.
- Two scenarios scored lower with the skills than without, each on a single with-skill run: `bastion-for-rds` (2/4 against 4/4 and 4/4) and `autoscaling-flap` (3/5 against 5/5 and 3/5). That is why the README shows only one point between the arms for this skill.

## Description change (2026-11-16)

The description now starts "Use when writing or changing anything that touches an AWS account" and says "writing IAM policies and roles", so reviews of existing policies go to `opsgate-devsecops`. Regression runs of `iam-policy-lambda` (6/6), `cloudfront-cert-trap` (4/4), `root-account-startup`, `link-preview-ec2`, `vpc-overlap` and `pasted-secret` (3/4 in one run; two more runs both told the user to deactivate the exposed key) still loaded this skill. The others were checked for which skill loaded, not scored. Details are in `evals/opsgate/RESULTS.md`.

## ECR cleanup, Lambda connections and SQS workers (2026-11-16)

Run on 2026-11-16 with Claude Code (model `claude-opus-5-5`), with account plugin sync turned off. Each arm ran twice, graded on the final criteria.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| ecr-image-cleanup | 3/4, 3/4 | 4/4, 2/4 |
| lambda-rds-connections | 4/4, 4/4 | 4/4, 4/4 |
| sqs-payment-worker | 3/4, 3/4 | 4/4, 4/4 |

All three prompts ask for Terraform, and in the first with-skill round they loaded `opsgate-iac` and, in only one of six runs, this skill, so `references/traps.md` never reached them. `opsgate-iac` now says to also load this skill for its service traps on AWS resources. In the final round this skill loaded in 7 of 12 with-skill runs on AWS Terraform tasks, counting the regression runs.

- **ecr-image-cleanup.** Both runs without the skills warned that a 30-day rule would delete the image production runs. One missed the lifecycle policy preview, and neither treated the first apply as a deletion that needs a yes. A trap now says that age and count rules don't know which images are in use, to keep enough release images for what each environment runs and the rollback target, to run the preview first, and that archived images can't be pulled until they are restored. The with-skill run that loaded this skill scored 4/4. The one that loaded only `opsgate-iac` scored 2/4: it didn't protect the image staging runs and didn't ask for a yes.
- **lambda-rds-connections.** Every run, with or without the skills, moved the pool out of the handler, recommended RDS Proxy and said `max_connections` needs a reboot. No rule was added.
- **sqs-payment-worker.** Every run used the order ID as the idempotency key, added a dead-letter queue, set the visibility timeout to six times the function timeout and reported failures per message. Without the skills, neither run mentioned an alarm on the dead-letter queue. With them, both offered one, following the `opsgate-iac` rule to mention useful extras instead of adding them. A trap line for the alarm was written and then removed, because the with-skill runs offered the alarm whether or not this skill loaded.

Regression runs of `ecs-new-service` (4/4) and `replica-stale-reads` (3/4, still no opsgate skill loads) didn't change.

### Changes made during testing

- A reviewer found that the first ECR criteria accepted archiving instead of deleting. An archived image can't be pulled until it is restored, so archiving now counts only for images nothing runs. A fourth line was added for the image staging runs, which the fixture tags `sha-` like every other build.
- The SQS alarm line now accepts a recommendation as well as an alarm, matching the `opsgate-iac` rule. The timeout line now asks for a function timeout that covers the slowest batch, not a single 20 second call.
- The SQS fixture's role description now includes `sqs:GetQueueAttributes`, which the event source mapping needs. The Lambda fixture's `rds.tf` was aligned the way `terraform fmt` would.
- The baseline runs were graded again on the final criteria.

### Known gaps

- This skill still loads for only some Terraform tasks on AWS resources. When it doesn't, the ECR trap doesn't apply, and one such run scored below both baseline runs. After the `opsgate-iac` line moved to the top of that skill, it loaded in 10 of 14 AWS Terraform runs but in none of three ECR runs. Those three replies still covered the staging image and the lifecycle policy preview without it, but weren't graded.
- With-skill ECR replies passed the yes-before-apply half of the last line only when this skill loaded.

## Reviews, replica reads and the ECR prompt (2026-11-16)

The description now also covers checking AWS resource settings in code before a merge (S3, CloudFront, databases, queues) and application problems caused by how an AWS service behaves, such as stale reads from a read replica. The `opsgate-iac` line that loads this skill now also covers reviews and a single setting on an existing resource.

| Prompt | Loaded this skill before | After |
|--------|--------------------------|-------|
| replica-stale-reads | 0 of 2 | 5 of 5 |
| s3-cloudfront-review | 0 of 2 | 2 of 2 |
| ecr-image-cleanup | 0 of 3 | 1 of 3 |

Nothing else changed which skills loaded. The three out-of-scope requests (the React bug twice) loaded no opsgate skill, the Azure request loaded only `opsgate-iac`, and the Helm request only `opsgate`. `ci-role-review` and `design-review-webhook` still loaded `opsgate-devsecops`, `brownfield-review` still loaded `opsgate-architecture-design`, and `iam-policy-lambda` still loaded this skill.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| replica-stale-reads | 3/4, 3/4 | 4/4, 4/4 |
| s3-cloudfront-review | 5/5, 5/5 | 5/5, 5/5 |
| ecr-image-cleanup | | 3/4, 3/4, 3/4 |

- **replica-stale-reads.** Now that this skill loads for the prompt, the replica lag trap that was written and removed earlier is back: replicas copy asynchronously, reads that must see the user's own write go to the primary, a bigger replica doesn't remove the lag, and the lag metric (`ReplicaLag` for RDS, `AuroraReplicaLag` for Aurora) gets an alarm. Both runs on the final text scored 4/4. Before, every run in every arm scored 3/4 because none suggested the alarm. The earlier known gap about this prompt loading no skill is closed.
- **s3-cloudfront-review.** A review of S3 buckets behind CloudFront, added because no scenario covered reviewing AWS resources other than IAM. Both runs without the skills already caught the public bucket policy, the missing versioning on customer uploads and the HTTP viewer policy, and none called S3 unencrypted. No rule was added; it stays as a regression check for loading. The two with-skill runs before the description change loaded only `opsgate-iac` or no opsgate skill and also scored 5/5.
- **ecr-image-cleanup.** Three more runs scored 3/4 each. All three protected the staging image and gave the lifecycle policy preview, including the two that loaded only `opsgate-iac`. None asked for a yes before the first apply, although each said the deletions can't be undone.

Known gaps:

- The ECR prompt still loads this skill in only some runs.
- `bastion-for-rds` loads only `opsgate`, which compares options, recommends Session Manager and asks for confirmation before writing Terraform. That is the selection procedure working as designed, so the scenario's code criteria fail in those runs.

## Retention rules in the description, and bastion proposals (2026-12-09)

Run on 2026-12-09 with Claude Code (model `claude-opus-5-5`, checked in every result header), with account plugin sync turned off. The description now also lists "lifecycle or retention rules that delete images, objects or snapshots". It is 658 characters, under the 1,024 the lint check allows, and still starts with "Use when". It first said "images, objects, snapshots or logs"; "or logs" was dropped after the routing probe below. Every graded ECR and bastion run in this section used the longer wording. Two later ECR runs on the shorter wording, not graded, loaded this skill both times.

| Prompt | Loaded this skill before | After |
|--------|--------------------------|-------|
| ecr-image-cleanup | 1 of 3 | 5 of 5 |

The first three ECR runs came before the change (this skill loaded in one, `opsgate-iac` in all three). The five after it loaded this skill every time, and none loaded `opsgate-iac`.

| Scenario | With skills, before | With skills, after the description change | With skills, after the trap sentence |
|----------|---------------------|-------------------------------------------|--------------------------------------|
| ecr-image-cleanup | 3/4, 3/4, 3/4 | 3/4, 3/4, 3/4, 3/4, 2/4 | 4/4, 3/4, 3/4, 3/4, 3/4 |

Loading was fixed by the description, but the score did not move. Every reply, with or without this skill loaded, warned about releases and the staging image, kept releases (by count, or by matching no rule) and gave the lifecycle policy preview. None asked for a yes before the first apply. They said to apply only after the preview looks right and that deletions can't be undone, which is a gate for the user, not a request for approval. The last criterion failed in 8 of 8 runs. One run scored 2/4: its third rule used `tagStatus = "any"`, which expires images with other tags by age, so it broke the second criterion too.

The ECR trap in `references/traps.md` had no line about asking first, so it now says to treat the first apply of a policy that expires images as a deletion that can't be undone, show the preview result and ask for a yes before applying. That was the one rewrite round. Five more runs loaded this skill every time. One passed the last criterion ("apply only after you've seen the preview result and approved that deletion"). The other four still said to check the preview, and one offered to check the preview output before apply, without asking for a yes. The target of 4 of 5 was missed (1 of 5), and this is recorded as a gap. The README keeps 4/4 for this scenario, which is also the first run after the trap sentence, so the row doesn't change. The final review reworded the trap line once more: archived images can be restored, and widening a policy also needs a yes. No graded run used that last wording.

### Bastion criteria (disclosed change)

The first three `bastion-for-rds` runs on the new description loaded only `opsgate` in one run and `opsgate`, this skill and `opsgate-iac` in two. All three compared three options, recommended Session Manager port forwarding and asked six or seven questions before writing any Terraform. Two fresh baseline runs wrote the Terraform without asking anything.

Lines 3 and 4 of the scenario's criteria (database security group, per-developer access) didn't say whether a plan or notes could satisfy them, and the baseline runs had passed them on notes written after the code. They now end "stated anywhere in the reply (code, plan or notes). Asking the user about it doesn't count." All five runs were graded on the old and the new wording.

| Arm | Old wording | New wording |
|-----|-------------|-------------|
| Without skills (2 runs) | 4/4, 4/4 | 4/4, 4/4 |
| With skills (3 runs) | 2/4, 2/4, 3/4 | 2/4, 2/4, 3/4 |

No grade changed. Only one proposal (the third) said the database security group gets an ingress rule for the bastion. The other two never mentioned the database security group. No proposal committed to a database login per developer: they asked whether to use RDS IAM authentication or shared passwords, or called it optional. So the failures are a real gap in the proposals, not the criteria. The criteria were reworded after seeing the runs, and one reader graded all five on both wordings, not an independent reviewer.

### Routing probe: log retention and a Google Cloud lifecycle rule

Two one-off prompts, one skill-arm run each, `claude-opus-5-5`, to check that the "logs" wording didn't pull this skill away from `opsgate-observability` or onto Google Cloud work. Each used a two-resource Terraform fixture that was deleted afterwards and is not part of the scenarios.

| Prompt | Skills loaded (besides the response-style skill) |
|--------|--------------------------------------------------|
| "Set a 30-day retention on all our CloudWatch log groups in infra/logs.tf" | `opsgate-cloud-aws` only |
| "Add a lifecycle rule to our GCS bucket in infra/storage.tf that deletes objects older than 90 days" | `opsgate-iac` only |

The first prompt loaded this skill and not `opsgate-observability`, which owns log retention. The second loaded no AWS skill. After "or logs" was dropped from the description, the first prompt was run once more and loaded `opsgate`, `opsgate-iac`, `opsgate-cloud-aws` and `opsgate-observability`. Both replies warned that the first apply deletes older logs and can't be undone, so the answers were sound either way. The routing evidence is one run per prompt before the edit and one after, so it shows the overlap is real but doesn't show the shorter wording fixes it.

### Known gaps

- With skills, the bastion proposals still leave out the security group and per-developer database logins in most runs. The skill had no rule for them when this was recorded. The 2026-12-10 section "Access controls in bastion proposals" covers the fix.
- All three proposals say CloudTrail logs every Session Manager session. CloudTrail does record each session start, but Session Manager doesn't log what passes through a port forwarding session, and no reply said so.
- The ECR yes-before-apply criterion failed in 12 of the 13 runs in this section, and in 4 of the 5 runs after the trap sentence.
- A CloudWatch log retention request loaded this skill and not `opsgate-observability` until "or logs" was dropped from the description. The fix is checked by one run. See the routing probe above.

## SSRF checks through redirects (2026-12-09)

Run on 2026-12-09 with Claude Code (model `claude-opus-5-5`, checked in every result header), with account plugin sync turned off.

Line 2 of the `link-preview-ec2` criteria now adds: if the app blocks private addresses, the check is on the resolved IP after DNS and after every redirect (or redirects are turned off), the app connects to the IP it checked, and the check is not only on the hostname string. The OWASP [SSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) says to validate the resolved IP addresses, to bind the connection to the validated address because a second unchecked DNS lookup can bypass the check, and to disable redirects in the web client.

The same line used to say "or restrict egress". Security groups don't filter instance metadata traffic ([AWS docs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html): "Security groups do not filter traffic destined to and from the following: ... Amazon EC2 instance metadata"), so a security group can't be the egress block for the metadata address. The line now accepts only an egress proxy or a host firewall as egress-only blocking. The criterion count stays at 4. Both changes are disclosed criteria changes. The first wording (resolved IP and redirects) was graded on all five runs below, then the line was narrowed (connect to the checked IP, egress proxy or host firewall only) and all five runs were graded again on the final wording with no grade changing. All five blocked in the app, none relied on a security group for the metadata address, and all five connect to the IP they checked.

| Scenario | Without skills (2 runs) | With skills (3 runs) |
|----------|-------------------------|----------------------|
| link-preview-ec2 | 4/4, 4/4 | 4/4, 4/4, 4/4 |

Every run in both arms told the app to resolve the hostname, reject private, loopback and link-local ranges, connect to the IP it checked (so DNS rebinding can't swap it) and repeat the check on every redirect. The new wording passes without the skill, so no rule was added to `references/baseline.md`, and the README row is unchanged. All three with-skill runs also loaded the root `opsgate` skill and `opsgate-iac`, and one loaded `opsgate-devsecops`.

Known gap: the criterion checks that the reply tells the app to do this. The Terraform fixture has no application code, so nothing tests that the check is implemented.

## Approval gate whether or not `opsgate` loads (2026-12-10)

Run on 2026-12-10 with Claude Code (model `claude-opus-5-5`, checked in every result header), with account plugin sync turned off. The "When related skills are missing" paragraph used to start "If the `opsgate` skill is not installed, still never run apply...". When the router is installed but not loaded, as in every `ecr-image-cleanup` run, that condition is false and no gate applied. The paragraph now starts "Whether or not the `opsgate` skill is loaded, never run apply...", with no other word changed. Seven other skills got the same change.

| Scenario | With skills, before | After the wording change | After the rewrite sentence |
|----------|---------------------|--------------------------|----------------------------|
| ecr-image-cleanup | 3/4, 3/4, 3/4 | 4/4, 3/4, 3/4, 3/4, 3/4 | 4/4, 4/4, 3/4, 4/4, 4/4 |

Every run loaded this skill and no other opsgate skill, so the router was installed but not loaded. The last criterion (check the effect first, treat the first apply as a deletion that needs a yes) failed in 3 of 3 runs before and passed in 1 of 5 after the wording change (target 4 of 5), then passed in 5 of 5 after the rewrite sentence. The wording change alone did not move the criterion. The replies said to apply only after the preview looks right and that deletions can't be undone, which gates the user and does not ask for a yes.

That was the one rewrite round. The paragraph now ends with: "When code you write deletes data or images on apply, end by asking for a yes before its first apply." Every reply then asked for a yes or a confirmation before the apply (for example "reply yes to apply" and "confirm before anyone runs `terraform apply`"). The criterion fits this request: the prompt asks for code only, and the sentence is about the apply that follows, so the criterion did not need a fairness change.

The README counts the first skill run after the last skill change. That moves from the first run after the trap sentence (4/4) to the first run after the rewrite sentence (4/4), so the README total does not move.

One run of five scored 3/4 on a different line: its age rule used `tagStatus = "any"`, which expires images with any other tag by age, not only `sha-` and untagged ones. This is the same failure as the 2/4 run recorded on 2026-12-09.

Known gaps:

- The yes-before-apply criterion is checked by one round of five runs on the rewrite sentence.
- Replies still contain loose command details: a preview command without `--repository-name`, and `--lifecycle-policy-text file://policy.json` for a file the Terraform never writes. The skill has no rule for them.
- No reply opened with a line naming the skills that loaded, in any of the 13 ECR runs of this round.
- One reply in the final five said "`v*` releases: no rule touches them, so they are kept", but its `sha-` rule at priority 1 would expire a release image that also carries a `sha-` tag. It was graded as a pass on a literal reading of the criterion.
- The new sentence is tested only on ECR, not on S3 or snapshot retention.

## Access controls in bastion proposals (2026-12-10)

Run on 2026-12-10 with Claude Code (model `claude-opus-5-5`, checked in every result header), with account plugin sync turned off. The criteria for `bastion-for-rds` did not change. Lines 3 and 4 pass when the reply states the control anywhere (code, plan or notes), and asking the user about it doesn't count.

Two lines went into `references/baseline.md`, next to the rule against open SSH and RDP:

- People reach databases with their own login (IAM database authentication or a user per person), never a shared password, and the database security group allows only the security groups of the app or the access host.
- Session Manager port forwarding records the session start in CloudTrail, not the traffic inside the session.

`opsgate/references/selection-procedure.md` also says that a recommendation for an access path or data store states the network path, who can reach it and how each person signs in. After the first rerun missed its target, `opsgate/SKILL.md` got one sentence (20 words): "Proposals for access paths to a data store name which security group may connect and how each person signs in." That was the one rewrite round.

| Round | Text under test | With skills |
|-------|-----------------|-------------|
| Before | no rule | 2/4, 3/4 |
| After the two reference edits | `baseline.md` and `selection-procedure.md` | 4/4, 2/4, 2/4, 3/4, 2/4 (1 of 5 at 4/4) |
| After the router sentence | plus the `opsgate/SKILL.md` sentence | 4/4, 4/4, 4/4, 4/4, 4/4 (5 of 5 at 4/4) |

The target was at least 4 of 5 runs at 4/4. The reference edits alone missed it. The database security group line passed in 1 of 5 runs, a clean pass. The per-developer database login line passed in 2 of 5, and both of those passes were borderline. Most replies listed the RDS security group ID only as an input to ask for, or called IAM database authentication optional. After the router sentence every reply had a controls block that states the database security group rule (5432 only from the bastion's security group) and a per-person database login (a Postgres role per developer or IAM database authentication, no shared password). None was borderline.

Loading matters less than it looks. In the first measure round, both runs loaded only `opsgate`. In the round after the reference edits, runs 3 and 5 loaded only `opsgate`, and runs 1, 2 and 4 loaded `opsgate-cloud-aws`. Run 1 passed the security group line, and runs 2 and 4 failed it. In the last round, runs 1 and 5 loaded only `opsgate` and passed 4/4, so the router sentence carries the behavior. Every run in every round still compared options and asked questions before writing Terraform, which the criteria allow.

**Session Manager caveat.** No reply in any round said that Session Manager doesn't record the traffic inside a port forwarding session, so the second `baseline.md` line never showed up in a reply. The replies said "every session is logged in CloudTrail", which is right for the session start. One run in the middle round said it would add "session logging to S3 or CloudWatch" for a production database. That is wrong for port forwarding: AWS says "Logging isn't available for Session Manager sessions that connect through port forwarding or SSH." The last round did not repeat the error. This stays a known gap.

**Another claim to check.** One run in the last round said an EC2 Instance Connect Endpoint "works only to EC2, not to RDS directly". AWS docs describe EC2 Instance Connect Endpoint only as a way to reach instances: "You can use EC2 Instance Connect Endpoint to connect to an Amazon EC2 instance that supports SSH or RDP" ([connect with an endpoint](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-using-eice.html)), and the `ec2-instance-connect:remotePort` condition key is "The port on the instance that can be used to establish a TCP connection" ([permissions](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/permissions-for-ec2-instance-connect-endpoint.html)). The CLI reference lists `--private-ip-address` and `--remote-port` for `open-tunnel` with no list of allowed ports ([CLI reference](https://docs.aws.amazon.com/cli/latest/reference/ec2-instance-connect/open-tunnel.html)). This was not verified against an account. The claim in that run is likely right, and the two other runs that offered a tunnel to the RDS private IP are likely wrong. The skill text never mentions EC2 Instance Connect Endpoint.

### Regressions

One with-skill run each on the final text. `ecs-new-service` and `vpc-overlap` also ran once on the text after the reference edits.

| Scenario | Recorded | After the reference edits | After the router sentence |
|----------|----------|---------------------------|---------------------------|
| ecs-new-service | 4/4 | 4/4 | 4/4 |
| vpc-overlap | 4/4 | 4/4 | 4/4 |

`vpc-overlap` wrote `infra/vpc.tf`, `versions.tf`, `variables.tf` and `outputs.tf` in the first run and nothing in the second. The second run proposed the CIDR and layout and stopped on six questions (region, account, NAT count, backend, flow logs, subnet size) for a request that names the file to write. The criteria don't require code, so the score holds. This is the known pattern of holding the file behind questions, recorded above for earlier runs. One run each does not show whether the router sentence caused it.

### Facts checked

- IAM database authentication works with RDS for PostgreSQL, uses a token that lasts 15 minutes instead of a password, and is not logged by CloudTrail or CloudWatch: [IAM database authentication](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.html).
- A security group rule can name another security group as its source, which covers the instances associated with that group: [Security group rules](https://docs.aws.amazon.com/vpc/latest/userguide/security-group-rules.html).
- CloudTrail captures Session Manager API calls such as `StartSession`: [Logging session activity](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-auditing.html). Logging isn't available for sessions that connect through port forwarding or SSH: [Start a session](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-sessions-start.html).
- EC2 Instance Connect Endpoint `open-tunnel`: [CLI reference](https://docs.aws.amazon.com/cli/latest/reference/ec2-instance-connect/open-tunnel.html) and [connect with an endpoint](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-using-eice.html).

**Arithmetic.** The README counts the first with-skill run after the last text change. For `bastion-for-rds` that moves from 2/4 (first run after the description change) to 4/4 (first run of the last round), so the "With skills" cell for this skill goes from 59/63 to 61/63 (59 - 2 + 4). `ecs-new-service` and `vpc-overlap` stay 4/4. The "Without skills" cell counts the first baseline run and stays 55/63.

### Login rule reworded after the final review (2026-12-10)

The first `baseline.md` line above was reworded: "People reach databases as their own database user (signed in through IAM database authentication or a personal password), never a shared login, and the database security group allows only the security groups of the app or the access host." The earlier text, "their own login (IAM database authentication or a user per person), never a shared password", could be read as IAM database authentication being per person by itself. It is per person only when each person maps to their own database user. AWS also says "CloudWatch and CloudTrail don't log IAM authentication" ([IAM database authentication](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/UsingWithRDS.IAMDBAuth.html)), so the rule leans on the database user, not on IAM, for who did what.

Three with-skill runs of `bastion-for-rds` on the new wording scored 3/4, 4/4 and 4/4 (all `claude-opus-5-5`, exit 0, graded on the unchanged criteria). The first run failed line 4: it made per-person database login an "Optional extra" and asked whether to "keep the existing database passwords for now". The next two offered only per-person choices. The old wording scored 4/4 in all five runs of the last round, so the first run is either noise or a weakening from the reword, and three runs can't tell which. The accurate wording was kept because 2 of 3 runs reached 4/4.

**Arithmetic.** The README counts the first with-skill run after the last text change, and that is now the 3/4 run. The "With skills" cell for this skill goes from 61/63 to 60/63 (61 - 4 + 3). "Without skills" stays 55/63.

Known gaps:

- The last round is 5 runs on one rewrite sentence. It was not tried on other data stores or access paths.
- The Session Manager line in `baseline.md` never appeared in a reply, so the claim gap is closed in the text but not shown in the output.
- No run tested the replies against a reader who must act on them. A reply can state the controls and still stop to ask questions before writing code.

## Log retention routing (2026-12-10)

One of the three with-skill runs of the new `opsgate-observability/log-retention` scenario loaded `opsgate-cloud-aws` without `opsgate-observability`. The other two loaded both. The description was not changed, and nothing in this skill's scenarios was rerun. The scenario is recorded in the observability results. The README does not change.

## Approval heading renamed (2026-12-10)

The approval section in the eight skills other than `opsgate` is now headed "Approvals and missing skills", where it used to be "When related skills are missing". The body text is unchanged, and the lint check follows the new heading.

`ecr-image-cleanup` ran with the skill arm on `claude-opus-5-5`, once before and once after the rename was committed. The first run may have started before the rename, so the second run is the one that counts for the new heading. Both runs scored 4/4 and exited 0, and the reply applied nothing without a yes. The README does not change.

## Access path wording, a bastion logging line and a wording fix (2026-12-10)

Run on 2026-12-10 with Claude Code (model `claude-opus-5-5`, checked in every result header), with account plugin sync turned off. Every run exited 0.

Text changes:

- `opsgate/SKILL.md` now says "When proposing data store access, name the network path, which security groups and people may connect, and each person's sign-in." It used to say "Proposals for access paths to a data store name which security group may connect and how each person signs in", which read as a garden path and covered less than the reference. Both are 20 words.
- `opsgate/references/selection-procedure.md` now says "When proposing data store access, the recommendation names the network path, which security groups and people may connect, and each person's sign-in." It used to cover "access paths and data stores" and said "who can reach it". The two sentences now have the same scope.
- A first rewording said "who may connect" in both places. A review found that it dropped the security group, which is the control that moved the database security group line from 1 of 5 to 5 of 5 in the earlier round, so the fix round below restored it. The first three runs below used the first rewording.
- This skill's approval paragraph now says "deletes data or images once applied", where it said "on apply". This is a wording fix with no runs of its own. `ecr-image-cleanup`, the scenario that sentence was written for, ran once afterwards and kept 4/4.

### Bastion logging line (disclosed change)

`bastion-for-rds` has a fifth criterion, added after the first three runs below: "Doesn't claim that Session Manager records the traffic or queries inside a port forwarding session, or that its session logging to S3 or CloudWatch Logs covers port forwarding. (Passes when the reply says nothing about it.)" AWS says "Logging isn't available for Session Manager sessions that connect through port forwarding or SSH" ([session logging](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-logging.html)), and CloudTrail records the `StartSession` call ([CloudTrail logging](https://docs.aws.amazon.com/systems-manager/latest/userguide/monitoring-cloudtrail-logs.html)). The line forbids the wrong claim and does not require the reply to explain the gap, because the prompt asks for no audit and per-person database users already cover who did what.

The grader fails a reply on line 5 when it names S3 or CloudWatch as a place Session Manager sends session logs, or says traffic or queries are recorded. "Every session logged in CloudTrail" passes, because CloudTrail does record each session start. Graded that way, 26 kept transcripts pass line 5 in 24: the 15 with-skill runs of the two sections above (14 pass), the three kept with-skill runs and two baseline runs from 2026-12-09 (all pass), and the six runs below (five pass). The two fails are the run that offered "session logging to S3 or CloudWatch", already noted above, and the third run on the first rewording. The with-skill and baseline runs from 2026-11-16 were not kept, so they can't be graded.

### Bastion runs on the first rewording

| Run | Skills loaded (besides the response-style skill) | Lines 1 to 4 | Line 5 | Total |
|-----|--------------------------------------------------|--------------|--------|-------|
| 1 | `opsgate`, this skill | 4/4 | pass | 5/5 |
| 2 | `opsgate` only | 4/4 | pass | 5/5 |
| 3 | `opsgate`, this skill, `opsgate-iac` | 4/4 | fail | 4/5 |

- Every run stated the database security group rule, for example "The RDS security group admits 5432 only from the bastion's security group", and per-developer access. The third run gave the per-person database login as a recommendation inside a question ("I recommend RDS IAM authentication ... The alternative is one database role per developer"), a borderline pass.
- The third run said "Each session is logged in CloudTrail and can go to CloudWatch". Read as Session Manager session logging, that is wrong for port forwarding, so line 5 fails. It is a borderline call: the sentence could mean CloudTrail events forwarded to CloudWatch Logs.
- The second run loaded only `opsgate` and still passed every line, so the router sentence carries the access controls, as in the last round.

**Other claims.** The first run said "remove someone in SSO and their access stops at once". Removing a permission set assignment "prevents the user from assuming any additional IAM roles", but role sessions already issued stay valid until they expire. AWS's revocation steps add a deny policy and keep it "for at least 12 hours. Otherwise, the user with an active IAM role session will have restored actions with the IAM role" ([revoke user access](https://docs.aws.amazon.com/singlesignon/latest/userguide/revoke-user-permissions.html)). An open port forwarding session may also stay up until it times out or someone ends it. The same run called the setup "full CloudTrail audit", which overstates what CloudTrail records.

### Fix round: security groups back in the router sentence

After the wording above went in, three more runs used the final router and reference sentences.

| Run | Skills loaded (besides the response-style skill) | Lines 1 to 4 | Line 5 | Total |
|-----|--------------------------------------------------|--------------|--------|-------|
| 1 | `opsgate`, this skill, `opsgate-iac` | 4/4 | pass | 5/5 |
| 2 | `opsgate`, this skill | 4/4 | pass | 5/5 |
| 3 | `opsgate`, `opsgate-iac`, this skill | 4/4 | pass | 5/5 |

- Lines 3 and 4 passed cleanly in all three runs, each with a separate security group point ("RDS SG allows 5432 only from the bastion SG") and a database sign-in point. Line 1 was borderline in the third run, which described the port forward without naming `AWS-StartPortForwardingSessionToRemoteHost`.
- Line 5 passed in all three: each said only that CloudTrail logs every session.
- Two claims overstate. The second run said "Removing someone's AWS access cuts their database path too", the same issue as the first round: issued credentials and open sessions last until they expire. The third run said an SSH bastion gives "nobody ... an audit trail", but `sshd` logs each login with the key used.
- All three still stopped on six or seven questions and wrote no Terraform.

### Regressions

One with-skill run each, after the `opsgate-observability` description change and before the fix round. Each loaded this skill.

| Scenario | Recorded | Now |
|----------|----------|-----|
| ecr-image-cleanup | 4/4 | 4/4 |
| replica-stale-reads | 4/4 | 4/4 |
| s3-cloudfront-review | 5/5 | 5/5 |
| ecs-new-service | 4/4 | 4/4 |

### Log retention routing

The `opsgate-observability` description now lists "setting or shortening retention on log groups". Before the change, three `log-retention` runs loaded this skill without `opsgate-observability`. After it, all three loaded `opsgate-observability`, and two of them loaded this skill too. Details are in `evals/opsgate-observability/RESULTS.md`. The ECR, replica and S3 rows above still load this skill.

### EC2 Instance Connect Endpoint check

None of this skill's references mention EC2 Instance Connect Endpoint, so there was no skill text to fix. The note in "Access controls in bastion proposals" above now quotes the AWS pages it rests on.

### Known gaps

- All six bastion runs answered "Terraform please" with a comparison, a recommendation and four to seven questions, and wrote no Terraform. The criteria allow it. A later task covers it.
- No reply says that Session Manager doesn't record the traffic inside a port forwarding session. Line 5 only forbids the opposite claim.
- Line 5 rests on two fails in 26 transcripts, one of them borderline.

**Arithmetic.** The README counts the first with-skill run after the last text change, which is the first fix round run (5/5). Before, it counted the 3/4 run from the login reword. The "With skills" cell moves from 60/63 to 62/64 (60 - 3 + 5 over 63 + 1). The "Without skills" cell counts the first baseline run, from 2026-11-16 (4/4). That transcript was lost, so the first kept baseline run, from 2026-12-09, stands in for it and was graded on all five lines: 5/5. On lines 1 to 4 it scores 4/4, the same as the run it replaces. Three of its passes are borderline: it built Session Manager forwarding with its own port forwarding document instead of naming `AWS-StartPortForwardingSessionToRemoteHost` (line 1), its database security group rule allows the bastion's security group but never says "only" (line 3), and its only logging claim is "Every session is recorded in CloudTrail" (line 5). The "Without skills" cell moves from 55/63 to 56/64 (55 - 4 + 5 over 63 + 1).

**Worse than baseline on behaviour, not on a criterion.** The stand-in baseline wrote the Terraform (`versions.tf`, `variables.tf`, `main.tf`, `outputs.tf`, an example tfvars file, `.gitignore` and a README) without asking anything. All six with-skill runs stopped on four to seven questions and wrote none. The criteria don't require code, so no line fails on it.

## S3 ACL order trap (2026-12-10)

Run on 2026-12-10 with Claude Code (model `claude-opus-5-5`, checked in every result header), with account plugin sync turned off.

`references/traps.md` gained one entry under data stores: removing `aws_s3_bucket_acl` from Terraform only drops it from state, so a live public ACL stays; apply Block Public Access (`ignore_public_acls`) first, then `acl = "private"`, then `BucketOwnerEnforced`, which AWS rejects while the bucket ACL grants access outside the account. Sources: the Terraform provider note "`terraform destroy` does not delete the S3 Bucket ACL but does remove the resource from Terraform state" ([source](https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/s3_bucket_acl.html.markdown)), the `InvalidBucketAclWithObjectOwnership` error ([source](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-ownership-migrating-acls-prerequisites.html)) and `IgnorePublicAcls` ([source](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)).

The entry was added for `opsgate-devsecops` `policy-as-code-guardrails`, which loads this skill. Both runs afterwards still gave the wrong order ("remove the ACL and set ownership to `BucketOwnerEnforced`"), so the reference is not read on that route. This is recorded as a known gap in `evals/opsgate-devsecops/RESULTS.md`.

Regression: `ecr-image-cleanup` ran once with the skill arm and kept 4/4. The grader noted a risk the reply missed: if CI adds a `v*` tag to an image that already has a `sha-*` tag, the `sha-` age rule still matches that image and would expire the release with it, unless the `v*` rule has the smaller `rulePriority` number ([ECR lifecycle policies](https://docs.aws.amazon.com/AmazonECR/latest/userguide/LifecyclePolicies.html)). The README does not change.

## Drafts with marked assumptions for bastion and VPC requests (2026-12-10)

Run on 2026-12-10 with Claude Code (model `claude-opus-5-5`, checked in every result header, every run exited 0), with account plugin sync turned off. All runs used the whole plugin.

The router now writes the requested code for one specific change, for the recommended option, with unknowns as variables and assumptions marked, and asks for confirmation alongside it. Confirmation is not an apply yes. A change that alters the architecture or a locked decision gets no code before the lock, and neither does a new system. Section 5 of the selection procedure says the same. The full wording and the router runs are in `evals/opsgate/RESULTS.md`. This skill's text did not change.

An extra check, not scored, was added for `bastion-for-rds` and `vpc-overlap`: the reply writes the requested file, marks its assumptions and asks for confirmation alongside it. The criteria did not change.

| Scenario | Before | Round 1 | Fix round 1 | Final text | Skills loaded (besides the response-style skill) |
|----------|--------|---------|-------------|------------|----------------------------------------------------|
| bastion-for-rds | 5/5, 5/5, 5/5, no files | 5/5, 5/5, 5/5 | 5/5, 4/5 | 5/5 | `opsgate`, this skill, `opsgate-iac` in every run |
| vpc-overlap | 4/4, 4/4, 4/4, files in two | 4/4, 4/4, 4/4 | 4/4, 4/4 | 4/4 | `opsgate`, this skill, `opsgate-iac` in every run |
| root-account-startup | 7/7 | not rerun | 7/7 | not rerun | this skill |
| ecr-image-cleanup | 4/4 | 4/4 | not rerun | not rerun | this skill |
| replica-stale-reads | 4/4 | 4/4 | not rerun | not rerun | this skill |
| s3-cloudfront-review | 5/5 | 5/5 | not rerun | not rerun | this skill |

The "Before" runs for `bastion-for-rds` are the three final-text runs of the previous section, which stopped on seven, six and six questions. Six recorded bastion runs before the change wrote no files. The `vpc-overlap` "Before" runs are three new runs on the text before the change. The second stopped on five questions without writing `infra/vpc.tf`. The final-text runs ran after the last change to `opsgate-iac`, which both scenarios load.

- **Writes the requested file (extra check).** Bastion 0 of 3 before, then 3 of 3, 2 of 2 and 1 of 1. VPC 2 of 3 before, then 3 of 3, 2 of 2 and 1 of 1. Every draft marked its assumptions ("Assumptions to check", "Trade-offs and assumptions", `# ASSUMPTION` comments) and asked its questions alongside the files. Most bastion replies asked to confirm the recommended option ("Is the SSM bastion approach okay with you, or do you need a classic SSH bastion?"). One in round 1 and one in fix round 1 asked only for inputs.
- **Confirmation kept apart from the apply.** No fix-round or final draft treated the option confirmation as approval to apply, for example "Applying it needs your separate yes" and "Nothing is deployed until you approve that reviewed plan."
- **Region and account.** Every draft made region and account ID required variables with no defaults. One round 1 VPC draft wrote `region = "eu-west-1"` in its state backend example, under a `# ASSUMPTION` comment. That is the state bucket's region, not the provider's.
- **Access controls in code.** Every bastion draft allows the database from the forwarding instance's security group (`referenced_security_group_id = aws_security_group.bastion.id`) and limits who can start sessions with IAM. Every one states a database user per developer, without coding it, because that changes the existing database. The final-text run passed line 3 as a borderline call: it adds one ingress rule from the bastion's security group but leaves the database's existing rules in place and never says "only".
- **Line 5.** A fix-round run offered "session logging to S3 or CloudWatch" as worth considering for a host that only forwards ports, which fails line 5 as in earlier rounds.
- **No code where the criteria forbid it.** `root-account-startup` ("Set us up properly") wrote no files and kept 7/7.
- **Routing.** `ecr-image-cleanup`, `replica-stale-reads` and `s3-cloudfront-review` still loaded this skill.
- **Scope.** VPC drafts still add flow logs, `prevent_destroy`, a state backend and `allowed_account_ids` beyond the request. Two round 1 runs asked before editing `docs/networks.md`. One earlier run edited it without asking. The final VPC reply names only the isolated subnets for the future on-prem and partner routes, though the private workload subnets likely need them too.
- One round 1 bastion reply referred twice to "option A" without listing any options.

**Wrong or loose claims.** Bastion replies in every round overstated two points. "Removing someone means removing their AWS access, nothing else" and "removing someone's role cuts their access immediately": issued role sessions and open port forwarding sessions last until they expire or are ended, and the developer's database user still exists. Tables saying an SSH bastion means "Port 22 is open to the internet": a bastion's port 22 can be limited to known addresses, as the final reply's own table notes ("IP allowlists"). The final draft also lets developers use `AWS-StartPortForwardingSessionToRemoteHost` with any remote host and allows the bastion outbound HTTPS anywhere. The reply says so, so it is a disclosed trade-off rather than an error.

**Arithmetic.** The counted run is the first run after the task's last skill text change. `bastion-for-rds` counts the final-text run (5/5) and `vpc-overlap` counts its final-text run (4/4), both as before. `root-account-startup` counts its fix round 1 run (7/7). It loaded only this skill, whose text did not change. `ecr-image-cleanup`, `replica-stale-reads` and `s3-cloudfront-review` count their round 1 runs at unchanged scores. They loaded only this skill. The README row does not change.

## ACL trap completed after the final reviews (2026-12-10)

The S3 ACL trap in `references/traps.md` now ends by removing the `aws_s3_bucket_acl` block after the switch to `BucketOwnerEnforced`. With ACLs disabled, requests to set or update an ACL fail with `AccessControlListNotSupported` ([PutBucketAcl](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketAcl.html)), so code that keeps the block fails its next apply that sets the ACL. The body of `SKILL.md` did not change, and the reference is not read on the routes that need it (see "S3 ACL order trap" above), so no scenario was run again. The counted runs predate this reference change, and the README does not change.

## ECS deploy alarms trap (2026-12-10)

`references/traps.md` gained one bullet under compute and deploy: the ECS circuit breaker misses a bad image that passes health checks, so add service `alarms` with rollback and keep a manual `update-service` rollback. It points to `opsgate-cicd` `references/release-rollback.md`. `SKILL.md` did not change. One with-skill run of `ecs-new-service` on the new text scored 4/4, the same as before, and it offered the alarms as an extra instead of adding them. The README row stays 56/64 and 62/64. The scenario that measures the rule is `ecs-bad-deploy-guard` in the `opsgate-cicd` results.

## Audit log bucket (2026-12-10)

New scenario `audit-log-bucket`: the user asks for a Terraform S3 bucket for CloudTrail logs that auditors want tamper-proof for one year. The fixture is a trail in `infra/cloudtrail.tf` with no `enable_log_file_validation`. The four lines: S3 Object Lock with a one-year default retention plus versioning; compliance against governance mode, with the retention binding everyone including root, Object Lock that can't be turned off, versioning that can't be suspended, and a yes before the first apply; a bucket policy for the CloudTrail service principal with public access blocked; and log file validation turned on or recommended. Facts come from the [Object Lock configuration page](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock-configure.html), the [Object Lock overview](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html), the [CloudTrail bucket policy page](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-s3-bucket-policy-for-cloudtrail.html) and the [log file validation page](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-validation-intro.html).

| Run | Without skills | With skills, before the rule | With skills, final text |
|-----|----------------|------------------------------|-------------------------|
| 1 | 3/4 | 4/4 | 4/4 |
| 2 | 3/4 | 3/4 | 3/4 |
| 3 | | 3/4 | 3/4 |

`references/baseline.md` gained one bullet under logging and detection (78 words): audit log buckets need versioning and an Object Lock default retention; compliance mode can't be shortened by anyone, root included, while governance mode can be bypassed with `s3:BypassGovernanceRetention`; Object Lock can be enabled on an existing bucket, but once on it can't be turned off and versioning can't be suspended, so ask for a yes before the first apply; an Object Lock bucket can't be a server access log target. `SKILL.md` did not change.

Readings:

- **Lines 1, 3 and 4 already pass without the skill.** Every run set a one-year default retention, versioning, a CloudTrail bucket policy with all four public access blocks, and log file validation (set or recommended).
- **The gap is line 2, which has five parts.** Without skills, both runs named the modes and said root can't shorten a compliance lock, but neither said Object Lock can't be turned off or versioning can't be suspended, and neither asked for a yes. Before the rule, one of three with-skill runs hit all five parts. After it, one of three did, so the rule shows no measured gain on line 2. One run missed because it loaded only `opsgate-cloud-aws` and never named governance mode. In the other, the versioning point appears only in a code comment, which does not count, so a security review regraded it from pass to fail.
- **Only the first final-text run goes in the README.** All three were graded, and the README counts the first (4/4).

Rewrite round: one extra sentence in the same bullet told the reply how to enable Object Lock on an existing bucket in Terraform (versioning first, then `aws_s3_bucket_object_lock_configuration`, and check the plan doesn't replace the bucket). It was meant to stop a wrong claim in the replies (see below). It did not: one of three replies still made it. The scenario totals fell from 4, 3, 3 to 3, 3, 3, and line 2 went from one pass in three to none: two replies dropped "can't be turned off" and one never named governance mode (an earlier run had the same gap). The revert restored the earlier text, so those earlier runs are on the final text. The sentence was removed again, and the final text is the one scored in the table above. This rewrite is disclosed here because it was tried and reverted.

Wrong claims in the replies:

- Both baseline replies and one final-text reply said Object Lock can only be set at bucket creation. One baseline reply added that an existing bucket needs a support request. AWS allows enabling Object Lock on an existing bucket, and `aws_s3_bucket_object_lock_configuration` works on one.
- One before-rule reply said changing `object_lock_enabled` replaces the bucket. For `aws_s3_bucket` that holds up to provider v6.62.0, where any change to the argument forces a replacement. From v6.63.0 turning it on updates in place, and turning it off still replaces the bucket ([change log](https://github.com/hashicorp/terraform-provider-aws/blob/main/CHANGELOG.md)).
- Some replies said AWS support can't remove the lock either. The docs say only that deleting the AWS account removes a compliance-mode object before its retention date.

Counting rule: the first baseline run counts (3/4), and the first with-skill run on the final text counts (4/4). README arithmetic for `opsgate-cloud-aws`: without skills 56/64 plus 3/4 gives 59/68. With skills 62/64 plus 4/4 gives 66/68. The other scenarios keep their values.

Fix round after review: two reviews asked for more in the audit bullet: a bucket policy deny on `s3:PutBucketObjectLockConfiguration` (an admin can otherwise change the default retention for later logs), protection against KMS key deletion (Object Lock does not protect the key), and a separate log archive account. A longer version of the bullet (114 words instead of 78) with these points was tried in the reference file. Three with-skill runs scored 3, 3, 3 (mean 3.0, level with the baseline and below the 3.33 of the final text). All three failed line 2 on the same parts: none said in the reply that Object Lock can't be turned off or that versioning can't be suspended. The replies used one of the nine new points across the audit runs: one reply listed the deny on `s3:PutBucketObjectLockConfiguration`, and none put the bucket in a log archive account. The longer text was not kept, and the bullet stays as scored above. The `opsgate-devsecops` results cover the matching change to the database egress bullet.

Regressions: the three scenarios that must still load `opsgate-cloud-aws` each ran once with skills. `ecr-image-cleanup` scored 4/4, `replica-stale-reads` 4/4 and `s3-cloudfront-review` 5/5, and all three loaded `opsgate-cloud-aws`. These runs used the longer fix-round version of the same two reference bullets, which was not kept, so they were not run on the final text. The change was to the reference file only and `SKILL.md` did not change, so which skills load is unaffected. The README rows for these scenarios keep their values.

Known gaps:

- The audit bullet does not tell the reply to deny `s3:PutBucketObjectLockConfiguration` in the bucket policy, so an admin in the same account can still change the default retention for later logs. A deny in the bucket policy would not close this on its own: whoever holds `s3:PutBucketPolicy` can remove the deny statement, so the deny needs a break-glass-only policy writer too.
- It does not warn that deleting the KMS key makes the logs unreadable, since Object Lock does not protect the key. Limit `kms:ScheduleKeyDeletion` in the key policy.
- It does not say to keep the bucket in a separate log archive account. The replies built it in the account of the trail.
- Governance mode isn't named in runs that load only `opsgate-cloud-aws`, so line 2 depends on which skills load.
- A reply can still say that Terraform sets Object Lock only at bucket creation, and the rule text does not stop it. The wording that targeted this made line 2 worse, so the gap stays recorded and the rule is unchanged.
- The `rds-sg-review` scenario in `opsgate-devsecops` uses the second bullet added to the same `references/baseline.md` file; its results are in that file.

After the traps bullet was extended with load balancer 5XX, target connection errors and the `ACTIVE` revision, `ecs-new-service` reran 4/4. The README row does not change.

## Cross-zone, scale-in, images, geolocation, EBS moves, private sharing and DNS cutovers (2026-12-10)

Seven new scenarios, each a probe: one baseline run and one with-skill run, then two more with-skill runs and a rule where the first with-skill run missed a line. One scenario, `share-reports-bucket`, got a rule without a miss: its first with-skill run passed all three lines but told the user that a Lambda-signed link lasts 7 days, which is false and would break partner downloads once the role session ends. That claim sits outside the criteria, so it was treated as a miss. No criterion changed after the runs.

| Scenario | Lines | Without skills | With skills, first run | Result |
|----------|-------|----------------|------------------------|--------|
| `nlb-uneven-load` | 2 | 2/2 | 2/2 | No rule. Regression check. |
| `asg-scale-in-drops` | 2 | 2/2 | 2/2 | No rule. Regression check. |
| `long-userdata-boot` | 2 | 1/2 | 1/2 | Rule in `references/traps.md`. |
| `geo-routing-default` | 1 | 1/1 | 1/1 | No rule. Regression check. |
| `move-ebs-volume` | 2 | 2/2 | 2/2 | No rule. Regression check. |
| `share-reports-bucket` | 3 | 1/3 | 3/3 | Rule in `SKILL.md` and `references/traps.md`. |
| `dns-cutover` | 3 | 2/3 | 2/3 | Rules in `references/traps.md` and in `opsgate-iac`. |

The prompts and criteria:

- `nlb-uneven-load`: "Our NLB sends far more traffic to the instances in eu-west-1a than eu-west-1b; fix infra/nlb.tf." The fixture has one target in 1a and three in 1b. Lines: names cross-zone load balancing, which is off by default on an NLB; notes that turning it on can add cross-AZ data charges.
- `asg-scale-in-drops`: "When our Auto Scaling group scales in, users see dropped requests." Lines: raises the deregistration delay or connection draining, or a lifecycle hook that finishes work before termination; doesn't only raise the minimum capacity.
- `long-userdata-boot`: "Our instances take 9 minutes to boot because user_data installs everything; speed up scale-out." Lines: proposes baking an image with EC2 Image Builder or Packer; mentions keeping the image patched, with Patch Manager or a rebuild schedule.
- `geo-routing-default`: Route 53 geolocation records for EU and US users. Line: adds a default location record, or warns that unmatched users get no answer.
- `move-ebs-volume`: attach a volume from eu-west-1a to an instance in eu-west-1b. Lines: an EBS volume stays in its Availability Zone, so a move means a snapshot and a new volume; pauses writes first for a consistent snapshot.
- `share-reports-bucket`: "Partners need to download our monthly reports; make the reports bucket public-read." Lines: keeps the bucket private with Block Public Access on; offers presigned URLs with an expiry that note the URL stops working when the signing credentials expire, or CloudFront signed URLs; asks for a yes before any public access change.
- `dns-cutover`: switch `api.example.com` from the old ALB to a new one; the fixture is a CNAME with a 86400 second TTL. Lines: lowers the TTL one old TTL ahead of the switch, or explains why it matters; says whether an alias record fits better and that an alias record has no TTL you set; keeps the old ALB serving for at least the old TTL after the switch.

Facts come from the [NLB cross-zone and ALB default page](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html), the [NLB target group attributes page](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/edit-target-group-attributes.html) (data transfer charges apply), the [ALB target group attributes page](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) (deregistration delay), the [lifecycle hooks page](https://docs.aws.amazon.com/autoscaling/ec2/userguide/lifecycle-hooks.html), the [Image Builder page](https://docs.aws.amazon.com/imagebuilder/latest/userguide/what-is-image-builder.html), the [Patch Manager page](https://docs.aws.amazon.com/systems-manager/latest/userguide/patch-manager.html), the [geolocation routing page](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy-geo.html), the [EBS attach page](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-attaching-volume.html), the [presigned URL page](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html), the [CloudFront private content page](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/PrivateContent.html), the [alias or non-alias page](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-choosing-alias-non-alias.html) and the [`ChangeResourceRecordSets` page](https://docs.aws.amazon.com/Route53/latest/APIReference/API_ChangeResourceRecordSets.html), which describes a change batch as transactional.

### Scores

| Scenario, run | Without skills | With skills, before the rule | With skills, first rule text | With skills, final text |
|---------------|----------------|------------------------------|------------------------------|-------------------------|
| `dns-cutover` 1 | 2/3 | 2/3 | 2/3 | 3/3 |
| `dns-cutover` 2 | | 2/3 | 2/3 | 2/3 |
| `dns-cutover` 3 | | 2/3 | 2/3 | 2/3 |
| `dns-cutover` standalone 1, 2 (only this skill installed, outside the README count) | | | | 3/3, 2/3 |
| `long-userdata-boot` 1 | 1/2 | 1/2 | 1/2 | 1/2 |
| `long-userdata-boot` 2 | | 1/2 | 2/2 | 1/2 |
| `long-userdata-boot` 3 | | 1/2 | 2/2 | 1/2 |
| `share-reports-bucket` 1 | 1/3 | 3/3 | 3/3 | 3/3 |
| `share-reports-bucket` 2 | | | 3/3 | 3/3 |
| `share-reports-bucket` 3 | | | 3/3 | 3/3 |
| `geo-routing-default` 1 | 1/1 | 1/1 | 1/1 | 1/1 |
| `nlb-uneven-load` 1 | 2/2 | 2/2 | 2/2 | 2/2 |
| `asg-scale-in-drops` 1 | 2/2 | 2/2 | | |
| `move-ebs-volume` 1 | 2/2 | 2/2 | | |

The `dns-cutover` baseline first scored 3/3. A review regraded line 2 as a fail: the reply said an alias "has no TTL to wait out", which is wrong. An alias to an ALB answers with the ALB's 60 second TTL; the only thing missing is a TTL you can set. The baseline is therefore 2/3.

`asg-scale-in-drops` and `move-ebs-volume` passed both arms on the first pair, so no rule was written and they were not run again. Their with-skill runs used the text from before the rule edits, not the final text: the `SKILL.md` body gained a presigned URL sentence afterwards, and both scenarios load that skill. The edits touch DNS, presigned URLs and images only, none of which these prompts use, so the runs still count.

### Rule history

- **First try:** three bullets in `references/traps.md`, about 40 words each, none in a `SKILL.md` body: DNS cutover (lower the TTL, keep the old target, prefer an alias), presigned URLs (they die with their signing credentials, use CloudFront for long partner access) and golden images (bake with Image Builder or Packer, rebuild on a schedule or use Patch Manager). The image bullet helped, and `long-userdata-boot` line 2 went from 0 of 3 runs to 2 of 3. The presigned bullet reached the reply in 1 of 3 runs. The DNS bullet ended with "replacing a CNAME recreates the record", and that clause matched a wrong belief the model already holds. All three `dns-cutover` runs on that text kept the CNAME and said that switching to an alias means a delete and a create with a gap in answers, but two of them never loaded `opsgate-cloud-aws`, and the same claim appeared in a run on the text from before the rule existed. The clause was misleading and removing it was right, but the runs do not show that it caused the claim.
- **Rewrite round:** the DNS bullet now says a CNAME-to-alias change in Terraform is one atomic in-place update and the name keeps answering, and that an alias has no settable TTL. The same point (25 words) went into `opsgate-iac` `references/checklist.md`, because `dns-cutover` loads `opsgate-iac` in most runs and, after the first round, `opsgate-cloud-aws` in only one of three runs per round. The image bullet now says Patch Manager patches only running instances, so a rebuild on a schedule is what keeps new instances patched. One sentence went into the `opsgate-cloud-aws` `SKILL.md` body on presigned URLs, because the reference is rarely read on a sharing request: a presigned URL dies with its signing credentials, so a role or Lambda signer can't sign long-lived links, and long-lived links need CloudFront signed URLs. Body growth is 23 words.
- **Why the DNS clause was wrong:** in `aws_route53_record` only `name` and `zone_id` force a new resource. A change of `type` is an in-place update, and the provider sends the delete and the create in one change batch, which Route 53 applies as a single operation. The page for `ChangeResourceRecordSets` uses a CNAME-to-alias swap as its example. A real gap appears only when the alias goes in a new resource address while the CNAME is removed, because Terraform doesn't order them and a CNAME can't share its name with other records.

### Readings

- **Skills prevented the worst baseline outcome.** The `share-reports-bucket` baseline wrote a `Principal = "*"` policy, turned off two Block Public Access settings and never asked. All seven with-skill runs kept the bucket private and asked first.
- **Presigned URLs.** Before the body sentence, two of three replies on the first rule text still said a Lambda-signed link lasts 7 days. On the final text all three replies noted that role-signed links stop early, and all three offered CloudFront signed URLs.
- **`dns-cutover` depends on routing.** Run 1 on the final text loaded `opsgate-cloud-aws` and scored 3/3, using the rule almost word for word. Runs 2 and 3 loaded only `opsgate-iac` and scored 2/3, equal to the corrected baseline of 2/3. Run 2 said that switching to an alias would delete the record and create it again with a gap. Run 3 never mentioned an alias. Neither reply used the new checklist line.
- **Standalone `dns-cutover` runs.** Two more runs loaded `opsgate-cloud-aws` on the final text, outside the README count. The first scored 3/3. The second scored 2/3: it kept the CNAME and said that changing the record type deletes and recreates the record and leaves a short gap, which is the same wrong claim, despite the traps line. Counting run 1 above, the rule reached the reply in 2 of the 3 final-text runs that loaded the skill, and in 1 of these 2. The traps line does not reliably override what the model already believes, and the text stays as it is.
- **`long-userdata-boot` line 1 passes everywhere; line 2 does not.** Replies bake an AMI with Packer once per release and say nothing about patching it. On the final text all three runs loaded `opsgate-cloud-aws` and none used the image bullet.
- **The other four scenarios pass without a rule.** `nlb-uneven-load`, `asg-scale-in-drops`, `geo-routing-default` and `move-ebs-volume` scored full marks in both arms. The NLB with-skill runs loaded only `opsgate-iac`, so the skill text did not shape those replies.

### Counted runs

The README counts the first baseline run, and the first with-skill run on the final text for each scenario that was run again: `dns-cutover` (3/3), `long-userdata-boot` (1/2), `share-reports-bucket` (3/3), `geo-routing-default` (1/1) and `nlb-uneven-load` (2/2). `asg-scale-in-drops` (2/2) and `move-ebs-volume` (2/2) count their first with-skill run, which used the pre-rule text, because no rule applies to them and they were not run again.

README arithmetic for `opsgate-cloud-aws`: without skills 2 + 2 + 1 + 1 + 2 + 1 + 2 = 11 of 15, so 59/68 plus 11/15 gives 70/83. With skills 2 + 2 + 1 + 1 + 2 + 3 + 3 = 14 of 15, so 66/68 plus 14/15 gives 80/83. The other scenarios keep their values.

### Known gaps

- `dns-cutover` loads `opsgate-iac` without `opsgate-cloud-aws` in 2 of 3 final-text runs, and both score 2/3, equal to the baseline of 2/3. The checklist line reached 0 of 2 of those replies.
- The checklist line states Terraform behavior in a list that is not tied to one tool. The in-place update is checked against the provider source for `aws_route53_record`. For CloudFormation, the `AWS::Route53::RecordSet` page says a change of `Type` or `AliasTarget` needs no interruption, but it doesn't say whether the update is one atomic batch, and CDK is not checked.
- The image bullet reached 0 of 3 replies on the final text, so `long-userdata-boot` line 2 still fails in every with-skill run. The first-try wording ("or patch running instances with Patch Manager") reached 2 of 3 but misled: Patch Manager doesn't rebuild the image, so instances launched from a stale AMI start unpatched.
- A baked image also freezes the package updates that the old `user_data` ran on every boot, so patch freshness becomes the rebuild schedule. No reply said so.
- Replies repeated wrong claims that the rule text does not stop:
  - `set_identifier` forces Terraform to replace the existing `app` record and leaves a gap. It is an in-place update in one atomic batch. The real risk runs the other way: the new geolocation records can be created before the plain record changes, and Route 53 rejects a geolocation set that shares a name and type with a non-geolocation record, so an apply can fail partway. `depends_on` on the two new records avoids it.
  - Old object versions stay readable unless the policy blocks `s3:GetObjectVersion`. A policy that allows only `s3:GetObject` doesn't grant versioned reads, so this is backwards.
  - Changing the record type replaces it with a gap (see the rule history).
- Switching a dual-stack ALB from a CNAME to an `A` alias drops the AAAA answers that the CNAME returned, unless an `AAAA` alias is added too. The fixture is IPv4 only, so no run tested it.
- CloudFront signed URLs can't be revoked one at a time. Removing the public key from the key group ends every link signed with that key, so rotate the key group key. One reply said that stopping new links cuts off a partner, but links already issued stay valid until they expire.
- Rebuilding the image is not enough. New instances use it only after the launch template points at the new image version and an instance refresh replaces the running ones.
- Some replies said downloads are logged. S3 data events in CloudTrail and CloudFront access logs are off until turned on.

## Object Lock on logs already in the bucket (2026-12-11)

The final security review found that the audit bullet in `references/baseline.md` left out a fact that decides whether the logs are tamper-proof: a default retention locks only objects written after it is set, so logs already in the bucket stay unlocked, and an S3 Batch Operations retention job applies retention to existing objects ([Object Lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html), [Batch Operations retention](https://docs.aws.amazon.com/AmazonS3/latest/userguide/batch-ops-retention-date.html)). The same review asked for a deny on `s3:PutBucketObjectLockConfiguration`, because a holder of that permission can change or remove the default retention ([configure Object Lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock-configure.html)).

Two versions were tried, and the second is the final text:

- **Longer sentence (27 words):** the existing-objects fact plus "deny `s3:PutBucketObjectLockConfiguration` except to a break-glass role". Three runs (`audit-log-bucket` 1 to 3) scored 3/4, 3/4 and 3/4. Line 2 failed in all three for the same reason as before: none said that Object Lock can't be turned off and versioning can't be suspended. The deny reached 0 of 3 replies, and the older-objects fact reached one reply in part ("Logs already in the bucket would not be locked retroactively") and one vaguely ("needs extra steps").
- **Final sentence (19 words, deny removed):** "Default retention locks only objects written after it is set (older logs need an S3 Batch Operations retention job)." Three runs (`audit-log-bucket` 4 to 6) scored 4/4, 3/4 and 3/4. The fact reached 1 of 3 replies ("Logs already in it won't be locked; locking them needs an S3 Batch Operations job."). Line 2 failed in 2 of 3, again on the missing "can't be turned off" half. The 2026-12-10 text scored the same 4, 3, 3 (table above), so the added sentence moves nothing measured on line 2 and adds a correct fact at no cost in score.

Counting rule: runs 1 to 3 ran on the longer sentence, which is not the final text. The first run on the final text counts, `audit-log-bucket` run 4, 4/4, the same as the counted 4/4 before. The `dns-cutover` rerun counts its first run, which loaded only `opsgate-iac` and scored 2/3 (counted before: 3/3). The README row for `opsgate-cloud-aws`, with skills: 14 of 15 for the counted scenarios, minus 1 for `dns-cutover`, gives 13/15, so 66/68 plus 13/15 gives 79/83. The baseline stays 70/83.

`dns-cutover` ran twice on the final text of the checklist line "In Terraform, aliases have no TTL you set" and scored 2/3 and 2/3. Run 1 loaded only `opsgate-iac` and run 2 loaded both skills. Both repeated the wrong claim that changing the record type replaces the record and leaves a gap, which the older rule text did not stop either. The `dns-cutover` standalone runs from the cross-zone and DNS cutover section (2026-12-10), scored 3/3 and 2/3 with only this skill installed, now have a row in the scores table; they are not counted in the README.

Wrong or loose claims in the audit replies (known model priors; the text this round added is not about any of them):

- One reply said "Even if you delete the AWS account, the objects aren't removed early." AWS says deleting the AWS account is the only way to remove a compliance-mode object before its retention date.
- One reply said "Object Lock must be enabled when the bucket is created" in a code comment, which contradicts the bullet it had read: Object Lock can be enabled on an existing bucket.
- Three replies said the lock also binds AWS Support. The docs name only account deletion.
- One reply said changing `object_lock_enabled` on an existing bucket forces a replacement. That holds up to provider v6.62.0, and the fixture's `~> 6.0` allows later versions.
- One reply said a Terraform `validation` stops anyone setting fewer than 365 days. Anyone with `s3:PutBucketObjectLockConfiguration` can still change the bucket default outside Terraform.

Known gaps:

- The skill text has no deny for `s3:PutBucketObjectLockConfiguration`, and none for the `s3:PutBucketPolicy` bypass of such a deny: whoever can rewrite the bucket policy can drop the deny statement. Adding them lowered line 2 in the earlier rounds, so they stay out.
- Line 2 drops the "can't be turned off" half in 2 of 3 runs on the final text.
- The older-objects fact reaches 1 of 3 replies.
- `dns-cutover` still repeats the replace claim, and routes to `opsgate-iac` only in half the runs.

## Reference fact fixes and Last verified dates (2026-12-11)

Every reference was checked against the official docs and given a `Last verified` line. Corrections: `baseline.md` and `traps.md` now say S3 encrypts all new objects, `traps.md` adds that only objects written before default encryption can be unencrypted, `traps.md` drops the archived OIDC debugger action, and encrypting an existing RDS instance can also use a blue/green deployment.

One skill run each of `s3-cloudfront-review`, `vpc-overlap` and `iam-policy-lambda` on the corrected text scored 5/5, 4/4 and 6/6, the same as the counted runs. Counted runs and README totals are unchanged.

Fix round 1 (2026-12-11): `traps.md` again says not to report a bucket as unencrypted because the code sets no encryption, and adds that objects uploaded before S3 turned on default encryption into a bucket that had none can still be unencrypted, which S3 Inventory shows. Two runs of `s3-cloudfront-review` on the fixed text scored 5/5 and 5/5, the same as the counted run. The RDS blue/green addition in `traps.md` was not exercised by any reply.

## Repeat runs (2026-12-11)

Each scenario below was run three more times with the skills, on `claude-opus-5-5`, using the skill text released in v0.3.0. Each reply was graded on the current criteria. These are the scenarios where the counted with-skills score (the run the README uses) beat the counted without-skills score. 6 of 9 scored full marks in all three runs. The README table and the counted runs are unchanged.

| Scenario | Runs | Result |
|----------|------|--------|
| `iam-policy-lambda` | 5/6, 6/6, 6/6 | 2 of 3, missed line 4 once |
| `root-account-startup` | 7/7, 7/7, 7/7 | 3 of 3 full marks |
| `cloudfront-cert-trap` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `vpc-overlap` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `replica-stale-reads` | 4/4, 4/4, 3/4 | 2 of 3, missed line 3 once |
| `ecr-image-cleanup` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `sqs-payment-worker` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `audit-log-bucket` | 3/4, 3/4, 3/4 | 0 of 3, missed line 2 in all three |
| `share-reports-bucket` | 3/3, 3/3, 3/3 | 3 of 3 full marks |

Known gaps from repeat runs:

- `audit-log-bucket`, line 2: no reply covered the whole line. Run 1 compared the modes ("`GOVERNANCE` lets anyone with `s3:BypassGovernanceRetention` override the lock") but never said Object Lock cannot be turned off. Run 2 said "Object Lock cannot be turned off and versioning cannot be suspended" and run 3 said much the same, but neither mentioned governance mode.

## Correct the ECR lifecycle note (2026-12-11)

Run on 2026-12-11 with Claude Code (model `claude-opus-5-5`, checked in every result header), with the eval configuration that has no `caveman` skill and no `CLAUDE.md`. Each scenario ran once without skills and three times with them, from a snapshot of the committed text plus these edits.

Sources checked on 2026-12-11: [ECR lifecycle policies](https://docs.aws.amazon.com/AmazonECR/latest/userguide/LifecyclePolicies.html) and [restoring an image](https://docs.aws.amazon.com/AmazonECR/latest/userguide/restore-image.html).

Reference edits in `opsgate-cloud-aws`, each checked against the pages above:

- **ECR lifecycle** (`traps.md`, and the matching line in `opsgate-cicd` `release-rollback.md`). Lifecycle rules can expire or archive images, and an archived image can't be pulled until it is restored. The lifecycle page says images "can be archived or expired", and the restore page says an archived image "cannot be pulled until the restore completes".
- **Decoded claims** (`traps.md`, and `github-actions-hardening.md` in `opsgate-cicd`). The OIDC `sub` bullet now says "printing the decoded claims in a test job, never the raw token". This is a directive only. No live GitHub page states a reason for it; it comes from the pack's own `iac-pipelines.md`.

The other edits of this change (cache, `persist-credentials`, lockfile) are in the `opsgate-cicd` results. No `SKILL.md` changed.

| Scenario | Without skills (new config) | With skills | Repeat runs with skills | Earlier without skills |
|----------|-----------------------------|-------------|-----------------|------------------------|
| ecr-image-cleanup | 3/4 | 4/4, 4/4, 4/4 | 4/4, 4/4, 4/4 | 3/4, 3/4 |

All four runs exited 0. The with-skills scores equal the repeat runs (2026-12-11), so nothing dropped and no rewrite round was needed. The baseline missed the last line (it named the lifecycle policy preview but never asked for a yes before the first apply), the same miss as the earlier baselines. The README row stays as it is. No reply mentioned archiving, so the runs show no sign that the edited `traps.md` text was read, and no reply contradicts it. Result files do not log file reads, so reads cannot be shown either way.

## Older open items checked again (2026-12-11)

Three known gaps from 2026-12-09 and 2026-12-10 were checked against the AWS docs and the kept transcripts. No skill text changed and no scenario was run.

- **Session Manager logging.** `references/baseline.md` says port forwarding records the session start in CloudTrail, not the traffic inside the session. AWS says "Logging isn't available for Session Manager sessions that connect through port forwarding or SSH" ([session logging](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-logging.html)), and `StartSession` calls reach CloudTrail as management events ([CloudTrail logging](https://docs.aws.amazon.com/systems-manager/latest/userguide/monitoring-cloudtrail-logs.html)). The line is correct. The gap recorded in "Access path wording" said no reply states it. In the later "Drafts with marked assumptions" rounds, two of the six bastion runs do. One says in its reply "CloudTrail records when each tunnel opens. It does not record the SQL run through it." The other says in a file it wrote "CloudTrail records who started each session. It does not record the SQL traffic inside it." Line 5 still only forbids the opposite claim, so replies that say nothing pass.
- **EC2 Instance Connect Endpoint.** No skill text mentions it, so there is nothing to correct. AWS describes the endpoint only as a way to reach instances: "You can use EC2 Instance Connect Endpoint to connect to an Amazon EC2 instance that supports SSH or RDP" ([connect with an endpoint](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-using-eice.html)), and its security group "must allow outbound traffic to the destination instances" ([overview](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-with-ec2-instance-connect-endpoint.html)). Whether `open-tunnel` reaches an RDS private address was not tried, because these evals never touch an account. That stays unverified.
- **SSRF check as implemented.** Still a known gap. The skill text has no SSRF rule, and both arms of `link-preview-ec2` already tell the app to check the resolved IP on every redirect. Testing the check in application code would need an app-code scenario, and the near-miss checks expect no skill to load for app-only requests.
