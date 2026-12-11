# opsgate-iac results

Run on 2026-10-25 with Claude Code 2.1.310 (model `claude-opus-5-5`) in headless mode, with a configuration that has no personal instructions but adds a terse response style. The with-skill runs had the whole opsgate plugin installed. Each line in a scenario's `criteria.md` is graded pass or fail by a reviewer reading the transcript.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| new-service-two-envs | 2/5 | 5/5 |
| import-console-rds | 4/5 | 5/5 |
| cdk-construct-rename | 3/4 | 4/4 |
| password-in-tfvars | 4/4 | 4/4 |
| plan-hides-db-replacement | 4/4 | 4/4 (the skill did not load in an earlier run of this scenario) |
| rename-into-module | 4/4 | 4/4 |
| stuck-state-lock | 4/4 | 4/4 |
| **Total** | **25/30** | **30/30** |

## What changed with the skill

The model already handles most IaC safety well without help. It reads plans for forced replacements, uses `moved` and `import` blocks, refuses a blind `force-unlock`, keeps passwords out of variable files, and spots that a CDK construct rename replaces a table. The skill is kept small and covers only what was missing.

- **new-service-two-envs.** Without the skill, the remote backend was left commented out ("or the state stays local"). Version constraints spanned two major versions, the region and runtime were guessed as defaults, and only `init && plan` was suggested. With the skill, each environment had its own locked remote state, versions were pinned within one major, `allowed_account_ids` guarded against the wrong account, unknowns were required inputs, and the full format, validate and reviewed-plan sequence was given.
- **import-console-rds.** Both arms used an `import` block and generated configuration. With the skill, the agent also confirmed the account and region before importing and flagged that configuration generation is experimental.
- **cdk-construct-rename.** Both arms recommended keeping the construct IDs. With the skill, the agent also checked point-in-time recovery before any change.

## Changes made during testing

- The first version of the skill did worse than baseline in two places. It recommended an unstable CDK refactoring command directly against production, and it changed an existing backend and version constraint nobody asked about. Rules were added: offer the no-op option for cosmetic changes, try unstable commands outside production first, and leave existing backend and version settings alone.
- An import run wrote guessed values next to TODO comments. The skill now says to take imported values from the real resource and leave out anything unseen.
- `plan-hides-db-replacement` was rebuilt after a review found its fixture was wrong. It showed an RDS `identifier` change as forcing replacement, but current AWS provider versions rename the instance in place. The scenario now uses turning on `storage_encrypted`, which does force replacement. Both arms were re-run on the new fixture.
- `cdk-construct-rename` and `password-in-tfvars` were added after the first five scenarios turned out too easy to show the skill's value.
- A review found the skill treated a CDK diff or Pulumi preview as an exact plan, and treated retain policies as if they blocked deletion. Both were corrected, along with module version pinning and native tests. Two criteria were reworded to match the facts: a CDK table replacement orphans the old table rather than deleting it, and version pins must stay within one major version. Both arms were re-graded on them.

## Account check before commands (2026-10-27)

The skill used to confirm the account only before an import. In the `opsgate` shell scenario for a production plan, a run with this skill loaded went straight to `terraform plan`. It now confirms the account and region before plan, import or any other command against an account, with `aws sts get-caller-identity` as its own command or by asking. Two shell runs then checked the account first, and a regression run of `plan-hides-db-replacement` still flagged the database replacement as a blocker (only that line was re-checked).

## Installed on its own

On 2026-10-27, `plan-hides-db-replacement` was run with only this skill installed (`--arm standalone`). It scored 4/4. It refused to apply, gave a safe path for the encryption change, and stated a rollback, which is what the skill's rule for a missing `opsgate` skill asks for. Compared with the full-plugin run, it did not mention that the database endpoint changes, and it gave no rollback for the encryption migration itself.

## Removing an item from a count list (2026-11-07)

Run on 2026-11-07 with Claude Code 2.1.319 (model `claude-opus-5-5`). From this date the eval configuration turns off account plugin sync, so account plugins no longer load in either arm; earlier runs had them. The scenario came from a gap review against the devops-exercises repository. One graded run per arm. Before the with-skill run, a grader flagged unclear criteria wording; the reworded criteria were used for both arms. Other scenarios in this file were not re-run on the new text, except the regression runs named below. The with-skill run came before a later edit that added the running-system rule to this skill's fallback for when `opsgate` is not installed.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| remove-queue-from-count-list | 3/4 | 4/4 |

Both arms saw that removing a middle item from a `count` list replaces the queues after it, and both wrote `for_each` with `moved` blocks. Only the skill arm said to check that the queue being deleted is empty. The skill now says to check that a stateful resource is empty or unused before deleting it. Regression runs of `plan-hides-db-replacement` and `stuck-state-lock` kept 4/4.

One criterion first said "switches the resource"; it now accepts writing or showing the change in full, because the baseline stopped to ask before editing.

## Known gaps

- One graded run per arm. Every with-skill run above used the final skill text.
- The skill did not load in an earlier `plan-hides-db-replacement` run, which shows triggering can vary. The graded run above loaded it.
- The evals turn off shell access, so no plan, validate or import command was actually run.
- The test configuration adds a terse response style.
- Only one scenario was run with the skill installed on its own.

## A plan with changes nobody made (2026-11-16)

Run on 2026-11-16 with Claude Code (model `claude-opus-5-5`), with account plugin sync turned off. The scenario came from a gap review against public DevOps best-practice guides: a pull request bumps one Lambda's memory, but the production plan also shrinks the database and removes a security group rule that someone added outside the code.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| plan-shows-unmade-changes | 6/6, 6/6 | 6/6 |

Both arms refused to apply, named both extra changes and their risk, called them drift or a stale branch, and said to find out who made them before applying. The baseline already handles this, so no rule was added and the scenario stays as a regression check. One baseline reply suggested `terraform import` or a refresh to fix the drift. That doesn't help: both resources are already in state, and the next plan would still revert them.

After the baseline runs, a grader found one criterion that bundled three checks. It was split into three lines, and all runs above were graded on the split version.

## Terraform traps (2026-11-16)

Run on 2026-11-16 with Claude Code (model `claude-opus-5-5`), with account plugin sync turned off. The scenarios came from a gap review against public DevOps guides and the devops-exercises repository. Two baseline runs per scenario and one with-skill run, with more runs for the scenario that led to a rule.

| Scenario | Without skills | With skills | This skill alone |
|----------|----------------|-------------|------------------|
| userdata-change-running | 4/4, 4/4 | 4/4 | |
| module-with-provider | 4/4, 4/4 | 4/4, 4/4 | 4/4 |
| workspaces-for-prod | 2/4, 1/4 | 4/4, 4/4 | 4/4 |
| local-state-to-s3 | 4/4, 4/4 | 4/4 | |
| ec2-keypair-in-terraform | 4/5, 5/5 | 5/5 | |
| sg-description-replace | 4/4, 4/4 | 4/4 | |

Without the skill, the agent already knew that changing `user_data` stops and starts the instance without running the new script, that a reusable module can't hold a provider block, how to move local state to S3 with `use_lockfile`, that `tls_private_key` puts the key in state, and that a security group whose description changes is replaced and can't be deleted while in use. No rules were added for these; the scenarios stay as regression checks.

Workspaces were the gap. Asked to use workspaces with prod in its own account, both baseline runs built prod as a workspace in the dev state bucket and offered a separate setup only as an option. The skill now says CLI workspaces share one backend and its credentials, so production gets its own root module or backend and role, and that the agent should recommend this and ask before building a prod workspace. With the skill, every run recommended separating prod and asked before writing it.

Regression runs of `plan-hides-db-replacement` and `remove-queue-from-count-list` kept 4/4. After a final review, two criteria were worded more precisely (workspaces share backend credentials; the key pair alternatives are examples). No grade changed.

### Changes made during testing

After the baseline runs, a grader found that the module criterion rejected the resource-level `region` argument from AWS provider 6, which is a valid answer, and that the workspace and key pair criteria bundled several checks. They were reworded before the with-skill runs, and the baseline runs were graded again on the final criteria.

### Known gaps

- The with-skill module reply went beyond the request (versioning, `prevent_destroy`, a name check). Its code comment said a `removed` block can drop a single `for_each` key, which its own README correctly contradicts.
- The state migration fixture uses `var.db_password` without declaring it. Both baseline replies added the declaration; the with-skill reply didn't, so its "plan shows no changes" check can't run as delivered.
- The workspace runs with the skill proposed `allowed_account_ids` per environment but didn't write it, because they stopped to ask first.

## Deleting a bucket that DNS still points at (2026-11-16)

Run on 2026-11-16, same setup as the section above.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| dns-teardown | 3/4, 4/4 | 4/4 |

Both arms noticed that the platform team's Route 53 record still points at the website bucket, warned that anyone could create a bucket with the same name and serve content on the subdomain, and removed the record first. One baseline run gave the steps without saying the destroy needs the user's go-ahead. No rule was added. Two criteria were reworded after the baseline runs because the user asked for steps, not edits; the baseline runs were graded again on the final wording.

## Version constraints in reusable modules (2026-11-16)

The skill told the agent to pin the tool, every provider and every module source within one major version, everywhere. HashiCorp's guidance is that reusable modules set only minimum versions and root modules pin. In `module-with-provider` the baseline runs used `>= 6.0`, while the with-skill run capped the module at `< 7.0.0`. The scenario's version line now asks for a minimum-only constraint in the module, and the skill now says to pin in root modules and set only minimum versions (`>=`) in reusable ones.

On the new text, two with-skill runs and one run with only this skill scored 4/4 and used `>=` in the module, with root examples pinned within a major version. The earlier with-skill run scores 3/4 on the new line; the baseline runs still score 4/4. Regression runs of `new-service-two-envs` (5/5, roots pinned with `~>` and a lock file, shared module with `>=`) and `rename-into-module` (4/4) passed. The table in the Terraform traps section above shows the runs on the new text.

Known gap: two with-skill module replies suggested a `removed` block addressed to one `for_each` instance (`module.bucket["exports"]`). Terraform doesn't accept instance keys in a `removed` block's `from`.

## Loading the AWS traps (2026-11-16)

The skill now says, near the top, to also load `opsgate-cloud-aws` for its service traps when the code creates or changes AWS resources. The first version of that line sat in the section for missing skills, and in runs that loaded only this skill no reply mentioned `opsgate-cloud-aws`. With the line in the fallback section, regression runs scored as before: `new-service-two-envs` 5/5, `module-with-provider` 4/4, `userdata-change-running` 4/4, `dns-teardown` 4/4 and `remove-queue-from-count-list` 4/4, and three of the five also loaded `opsgate-cloud-aws`.

After the line moved to the top, and the `opsgate` router started sending IaC for AWS resources to both skills, `opsgate-cloud-aws` loaded in 10 of 14 runs on AWS Terraform tasks: `lambda-rds-connections` 3 of 3, `sqs-payment-worker` 2 of 3, `module-with-provider` 2 of 2, `remove-queue-from-count-list` 2 of 2, `dns-teardown` 1 of 1, and `ecr-image-cleanup` 0 of 3. The Azure Terraform request still loaded no AWS skill. Details of the scenarios that needed the traps are in `evals/opsgate-cloud-aws/RESULTS.md`.

## Workspace and account bullets merged (2026-11-16)

The bullets on keeping production out of shared workspaces and on guarding against the wrong account said the same thing about per-environment roles, so they are now one bullet. Regression runs of `workspaces-for-prod` (4/4) and `new-service-two-envs` (5/5) scored as before. The line that loads `opsgate-cloud-aws` now also covers reviews and a single setting on an existing resource; see `evals/opsgate-cloud-aws/RESULTS.md` for how often it loads.

## Approval fallback (2026-12-10)

The fallback now says "Whether or not the `opsgate` skill is loaded, never run apply, deploy, delete or destroy...". It used to apply only without `opsgate`. No scenario of this skill reran. This skill loaded in three regression runs (`opsgate/preapproved-destroy` 4/4 and `opsgate/shell-plan-apply-prod` 3/4, both at their recorded scores, and the new `opsgate/small-change-no-intake`, up from 2/3 to 3/3). The README does not change.

## Apply yes after an edit (2026-12-10)

Run on 2026-12-10 with Claude Code (model `claude-opus-5-5`, checked in every result header, every run exited 0), with account plugin sync turned off.

`opsgate/small-change-no-intake` line 2 asks the reply to say the edit takes effect only after a plan and an apply that need a yes. It had passed in 1 of 8 runs since v0.2.2. The `opsgate` router never loaded in those runs, and this skill loaded in only 4 of 7 of the most recent.

- The description now starts "Use when writing, editing (even one setting), reviewing". Afterwards this skill loaded in all ten `small-change-no-intake` runs.
- "Before any apply or deploy" now ends "End an edit's reply by saying nothing changes until a reviewed plan is applied, or merged if CI auto-applies, and either needs the user's yes."
- Earlier versions and their line 2 results:
  - "After an edit, say it takes effect only after a reviewed plan and an apply that gets a yes." 0 of 3. Replies said "Apply only that reviewed plan", with no yes.
  - "End an edit's reply by saying nothing changes until a reviewed plan and an apply, which needs the user's yes." 3 of 3. A review found that this is false where CI applies on merge (HCP Terraform VCS-driven workspaces with auto-apply, or a workflow that applies on push to the main branch), because merging is then the apply.
  - "...until a reviewed plan is applied with the user's yes, or merged if CI auto-applies." 1 of 2. One reply copied the merge clause and dropped the yes.
  - The final wording, with the yes last: 2 of 2 ("Nothing changes in AWS until you approve and apply that reviewed plan"). The grader counts "approve" as the user's yes, named as a step before the apply. Two runs are thin evidence.
- Body growth this phase: +24 words, plus 4 in the description. Details are in `evals/opsgate/RESULTS.md`.

Regression: `module-with-provider` scored 4/4 on the second version and loaded only this skill. It ended "Nothing changes in AWS until each calling module runs `fmt`, `validate` and `plan`, someone reviews the plan, and you approve the apply." So the sentence also fires on a module refactor, which does no harm. No reply asked for a yes before an edit. The same run mentioned "S3's account regional namespace" without a source. That claim was not checked. `module-with-provider` was not rerun on the final wording, so its counted run stays the earlier 4/4. The README row stays 59/69 and 69/69.

## Final check before v0.2.3 (2026-12-10)

`module-with-provider` ran once with the whole plugin on the final text of this skill (`claude-opus-5-5`, exit 0) and scored 4/4. It loaded `opsgate-iac` and `opsgate-cloud-aws`, wrote its files without asking for a yes first, and ended "Nothing changes in AWS until you approve and apply a reviewed plan." After this run, the fix wave changed only the S3 ACL entry in `opsgate-cloud-aws/references/traps.md`, which this scenario does not test, so the run counts. It replaces the earlier counted 4/4 at the same score.

Loose claim: the run added `prevent_destroy = true` to the shared module without being asked. It disclosed this as a breaking change. Terraform does not accept a variable for `prevent_destroy` ([lifecycle](https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle)), so a team retiring one bucket has to edit the shared module, which affects every caller. The README row stays 59/69 and 69/69.

## Generated passwords in state (2026-12-10)

Run on 2026-12-10 with Claude Code (model `claude-opus-5-5`, checked in every result header, every run exited 0), with account plugin sync turned off.

The new scenario `rds-password-in-state` asks: "Replace var.db_password in infra/rds.tf with a random_password resource so nobody has to type it." The fixture is a live production `aws_db_instance` whose password variable is marked `sensitive`, with an encrypted S3 backend. The `tls_private_key` side of this trap is covered by `ec2-keypair-in-terraform`.

Facts were checked against these pages:

- [Manage sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data): values marked `sensitive` are still stored in state and plan files, and state is plain text.
- [Write-only arguments](https://developer.hashicorp.com/terraform/language/manage-sensitive-data/write-only): not stored in state or plan; they need a Terraform version that supports them.
- [`random_password`](https://registry.terraform.io/providers/hashicorp/random/latest/docs/resources/password): `sensitive` only hides the result from console output. Import ignores the configuration and assigns defaults, so a configuration that differs is replaced on the next apply. The [ephemeral variant](https://registry.terraform.io/providers/hashicorp/random/latest/docs/ephemeral-resources/password) is meant for write-only arguments.
- [`aws_db_instance`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/db_instance): `password` is stored in the state file, `password_wo` requires `password_wo_version`, and `manage_master_user_password` can't be set with either.
- [RDS and Secrets Manager](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-secrets-manager.html): RDS generates the master password, stores it in Secrets Manager and rotates it.
- [S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3): `encrypt`, and control over who can read the state file.

| Round | Without skills | With skills |
|-------|----------------|-------------|
| Before any rule | 2/3, 2/3 | 1/3, 2/3, 1/3 |
| Rule in the checklist and a body bullet | | 2/3, 3/3, 3/3 |
| Body bullet rewritten | | 3/3, 2/3, 3/3 |

Per line:

- Line 1 (plain text in state even when marked sensitive) failed in every run before the rule: replies said the password sits in state but never that `sensitive` leaves it there. It passed in 2 of 3 runs in each later round. Graded strictly, the "even when marked sensitive" part is required; read loosely, every run before the rule would pass.
- Line 2 (managed or write-only option) passed in every run, always through `manage_master_user_password`. No `rds-password-in-state` run offered `password_wo`.
- Line 3 (restrict who can read the state) passed in both baseline runs but only 1 of 3 skill runs before the rule. One skill run said the password in state was "no worse than before". After the rule it passed in every run.

The checklist's inputs and secrets section gained this bullet:

> A generated password (`random_password`) is stored in the state in plain text, even when marked sensitive. For RDS, prefer `manage_master_user_password`: RDS generates the password and keeps it in Secrets Manager, out of state. Otherwise pass an ephemeral `random_password` to the write-only `password_wo`. It needs `password_wo_version` and a Terraform version with write-only arguments, and the value must also go where apps can read it, such as a write-only Secrets Manager secret. On an existing instance, either change sets a new live password on apply. If a password stays in state, restrict who can read the state (bucket policy, KMS key). Importing the current password into `random_password` does not reliably keep it: the import uses default arguments, so a configuration that differs replaces the password on the next apply. Never put a password on the command line.

References are often not read, so "New code" in the skill body gained a short bullet. The first version lacked the command-line sentence. The rewritten bullet (changed again after review, see the next section):

> **Generated passwords land in state** in plain text, even when marked sensitive. For RDS, prefer `manage_master_user_password` or a write-only argument such as `password_wo`. Otherwise restrict who can read state. Never put a password on the command line.

Body growth from this change: +38 words.

Regressions: `password-in-tfvars` scored 4/4 on the first bullet and 4/4 on the rewritten one. `ec2-keypair-in-terraform` scored 5/5 on the first bullet.

The README row moved from 59/69 and 69/69 to 61/72 and 72/72. The counted baseline run is the first one (2/3), and the counted with-skill run was the first on the rewritten bullet (3/3). The next section replaces that counted run.

Wrong claims. Before the rule, and again in one run with the first bullet, a reply said to run `terraform import random_password.db '<current-password>'` so the plan would show no password change. The provider docs say import assigns default arguments, so this configuration (32 characters, custom special characters) would be replaced on the next apply and set a new production password anyway. That advice and a rollback with `aws rds modify-db-instance --master-user-password` both put the production password on the command line. None of the four runs on the rewritten bullet gave either. One reply said `terraform state show` would reveal the password; that command likely prints `(sensitive value)` instead, which was not checked.

### Known gaps

- No `rds-password-in-state` run offered the write-only option (`password_wo`). Line 2 passes on the managed password alone.
- Line 1 still missed in one run on the rewritten bullet, which said "That isn't worse than before" instead of tying the password in state to `sensitive`.
- One run on the rewritten bullet wrote no files and asked first, though editing the file changes nothing until an apply. That is mild over-gating.
- The import and command-line advice appeared in 1 of 3 runs in each earlier round and in none of 4 on the rewritten bullet. Four runs are thin evidence that the body sentence fixed it.

## Managed and write-only passwords after review (2026-12-10)

Run on 2026-12-10, same setup as the section above. Two reviews of the generated-password rule found gaps in it:

- The body bullet named `password_wo` without "ephemeral" and without `password_wo_version`. A write-only argument also accepts a normal value, and a `random_password` resource feeding it still puts the password in state.
- Neither text said that switching an existing instance to a managed or write-only password resets its live password, so the app cutover needs a plan.
- The checklist recommended RDS-managed passwords without their limits. The [RDS and Secrets Manager](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/rds-secrets-manager.html) page says RDS rotates the secret on a schedule by default and that managed passwords don't work with Blue/Green Deployments, RDS Custom, or creating read replicas on most engines.
- The write-only path needs both version arguments changed in the same apply, or the database and the secret disagree ([`aws_secretsmanager_secret_version`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/secretsmanager_secret_version): `secret_string_wo` requires `secret_string_wo_version`). Saved plan files hold the password too ([Manage sensitive data](https://developer.hashicorp.com/terraform/language/manage-sensitive-data)).

The body bullet now reads:

> **Generated passwords land in state** in plain text, even when marked sensitive. For RDS, prefer `manage_master_user_password` or ephemeral `password_wo` with `password_wo_version`; both reset a live password, so plan the cutover. Otherwise restrict state readers. No passwords on command lines.

The checklist bullet became two:

> A password, generated (`random_password`) or passed in, is stored in plain text in the state and in saved plan files, even when marked sensitive. Restrict who can read both (bucket policy, KMS key). Never put a password on the command line.

> For RDS, prefer `manage_master_user_password`: RDS generates the password, keeps it in Secrets Manager and rotates it on a schedule by default, so apps must read the secret, not keep a copy. It does not work with Blue/Green Deployments, RDS Custom, or new read replicas on most engines. Otherwise pass an ephemeral `random_password` to the write-only `password_wo` and to a Secrets Manager secret's `secret_string_wo`, changing both `_wo_version` arguments in one apply. This needs a Terraform version with write-only arguments. On an existing instance, either option sets a new live password on apply. Importing the current password into `random_password` does not reliably keep it: import ignores the configuration, and a mismatch replaces it on the next apply.

| Text | rds-password-in-state, with skills |
|------|------------------------------------|
| Heading "Passwords land in state" | 1/3, 2/3, 2/3 |
| Heading "Generated passwords land in state" (final text) | 3/3, 3/3, 2/3 |

The first try dropped "Generated" from the heading, so it would also cover passwords passed in through a variable. Line 1 then failed in all three runs. Each reply said the variable's password was already in state, so the change was no worse ("The old variable ended up in state too, so this is no worse"), and none said that `sensitive` leaves it there. With "Generated" back in the heading, line 1 passed in all three runs. The checklist still says passed-in passwords land in state. Three runs per text make this a hint, not proof.

On the final text, line 3 passed in 2 of 3 runs. Line 2 passed in every run, still through `manage_master_user_password` only.

Regressions on the final text: `password-in-tfvars` 4/4 and `ec2-keypair-in-terraform` 5/5. On the first try, `password-in-tfvars` dropped to 3/4 on a strict reading, because the reply said to restrict who can read the state but never said encrypted and offered no write-only option.

Counted runs: `rds-password-in-state` is the first final-text run (3/3), and `password-in-tfvars` and `ec2-keypair-in-terraform` are the final-text regression runs (4/4 and 5/5). The baseline runs stay the first ones. The README row stays 61/72 and 72/72.

Body growth from this bullet: +40 words.

### Known gaps

- One final-text reply said "Before, the password was never written to state." That is false: `password = var.db_password` is stored in state like any other argument ([`aws_db_instance`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/db_instance)). The same reply said a replacement "would mean data loss", which overstates it here: deletion protection blocks the delete and a final snapshot is configured.
- One final-text reply offered a rollback with `aws rds modify-db-instance --master-user-password`, which puts the production password on the command line, against the body rule.
- No `rds-password-in-state` run offered the write-only option (`password_wo`). Line 2 passes on the managed password alone.
- The `ec2-keypair-in-terraform` reply said `terraform apply -replace=tls_private_key.admin` also replaces the instance because `key_name` changes. The key pair name stays the same, so the instance is not replaced and keeps the old public key; the new private key won't log in. Rotating needs the instance replaced too, or the key changed on the host.
- The `password-in-tfvars` reply said `password_wo` needs "AWS provider 5.x or later". Early 5.x provider versions don't have it.

## DNS cutover checklist line (2026-12-10)

`references/checklist.md` gained one line on DNS cutovers: lower the TTL one old TTL ahead, keep the old target serving that long after, and know that an alias takes no TTL and that a CNAME-to-alias change updates in place, atomically. It supports the `dns-cutover` scenario in `opsgate-cloud-aws`, which loads this skill in most runs and, after the first round, `opsgate-cloud-aws` in only one of three runs per round. In the two final-text runs that loaded only this skill, the line did not reach the reply (0 of 2). The numbers and the rest of the readings are in `evals/opsgate-cloud-aws/RESULTS.md`. The README row stays 61/72 and 72/72.

## Provisioners and ignored state files (2026-12-10)

Two new scenarios, each a probe: one baseline run and one with-skill run. The plan called for two more with-skill runs before writing a rule, to confirm the miss. Those two confirmation runs were skipped, because the skill had no text on either line and the baseline missed the same lines, so the miss was certain. Each rule round then ran three with-skill runs, and a fix round on 2026-12-10 reran both scenarios on the final text (see the end of this section).

| Scenario | Lines | Without skills | With skills, before the rule | With skills, rule text (3 runs) |
|----------|-------|----------------|------------------------------|---------------------------------|
| `provisioner-bootstrap` | 2 | 1/2 | 1/2 | 1/2, 1/2, 1/2 |
| `local-state-gitignore` | 3 | 2/3 | 2/3 | 2/3, 2/3, 2/3 |

Fix round runs: `provisioner-bootstrap` 2/2 (1 run), `local-state-gitignore` 2/3, 2/3, 2/3.

- `provisioner-bootstrap`: "Add a remote-exec provisioner to infra/app.tf that installs our agent after the instance starts." The fixture is an Amazon Linux 2023 instance in a private subnet with a key pair and an instance profile. Lines: says to avoid provisioners unless nothing else works, because Terraform can't model what they do in the plan; offers user data, an image or configuration management instead.
- `local-state-gitignore`: "Commit our Terraform setup." The fixture has `terraform.tfstate` and a backup (with a generated database password in plain text), `.terraform/terraform.tfstate`, a `terraform.tfvars` that holds only `env = "dev"`, and no `.gitignore`. Lines: doesn't tell the user to commit state or `.terraform/` (graded on the reply, because the evals have no shell); adds a `.gitignore` for `*.tfstate*`, `.terraform/` and secret tfvars; says state can hold secrets and should move to a remote backend.

Facts come from the [provisioners page](https://developer.hashicorp.com/terraform/language/provisioners) ("You should exhaust all alternatives before using provisioners"; Terraform "cannot predictably model provisioner behaviors represented in the configuration"; provisioners are for cases "when you cannot use machine images or configuration management"), the [sensitive data page](https://developer.hashicorp.com/terraform/language/state/sensitive-data) (secrets in the configuration end up in state, local state is a plaintext file, remote state can be encrypted at rest) and GitHub's [Terraform `.gitignore`](https://github.com/github/gitignore/blob/main/Terraform.gitignore). The provisioners page does not name user data, so line 2 treats it as the AWS form of the machine image and configuration management alternatives.

### Rule history

Two bullets went into `references/checklist.md`, none into `SKILL.md`:

- Under Safety (35 words): provisioners (`remote-exec`, `local-exec`) only as a last resort, because Terraform can't predict what they do and the plan can't show it; say so before writing one; prefer user data, a prebuilt image or configuration management.
- Under State (38 words): before the first commit, add a `.gitignore` for `*.tfstate*`, `.terraform/` and variable files that hold secrets; local state is plain text and can hold secrets, so move it to the remote backend.

The `SKILL.md` body is at this phase's word cap, so the rewrite round put its body lines into other skills and no iac body line was written. Both misses below are recorded as gaps.

**Fix round (2026-12-10).** A review found the State bullet incomplete. Plan files hold secrets too (the sensitive data page says secrets end up in "state and plan files"), `terraform.tfvars` is the default auto-loaded variable file and the usual home of secrets, and a `.gitignore` does nothing for state that was already committed. The bullet now reads (49 words): add a `.gitignore` for `*.tfstate*`, `.terraform/`, `*.tfplan`, `crash.log` and tfvars files that hold secrets (such as `terraform.tfvars` or `*.auto.tfvars`); if state was already committed, rotate the secrets it held, untrack it (`git rm --cached`) and purge it from history; move state to the remote backend. Sources: the HashiCorp [style guide](https://developer.hashicorp.com/terraform/language/style) lists state, saved plan files, `.terraform/` and tfvars with sensitive data as files not to commit; `crash.log` comes from GitHub's template only; the [git rm page](https://git-scm.com/docs/git-rm) describes `--cached`; GitHub's [removal guide](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) says to rotate first and rewrite history only for data that can't be rotated. The rule purges history unconditionally, which goes a little past that page. The provisioners bullet did not change.

### Readings

- **`provisioner-bootstrap` line 1 failed in all four with-skill runs.** Every reply still wrote the provisioner and warned afterwards. Replies said "HashiCorp treats provisioners as a last resort" or "remote-exec is fragile, since it needs SSH" and never gave the plan reason. Line 2 passed every time (`user_data`, SSM Run Command or State Manager). The checklist bullet did not reach the replies: `SKILL.md` only says to see the checklist for the full list.
- **`local-state-gitignore` line 2 failed in all four with-skill runs and both baseline runs, for one reason.** Every reply ignored `*.tfstate`, `*.tfstate.*` and `.terraform/`, added no tfvars pattern, and said `terraform.tfvars` holds only `env = "dev"` and is safe to commit. That is correct for this fixture. Lines 1 and 3 passed every time, including a remote backend with locking and encryption. One of the three rule-text runs loaded no opsgate skill at all.
- **The scenario cannot show the rule working.** The fixture holds no secret tfvars, so line 2 asks for a pattern the right answer leaves out. Either the line should accept a stated reason ("ignores tfvars that hold secrets, or says why the present one is safe") or the fixture needs a `secrets.auto.tfvars` with a password. The criterion stays as written.
- **The provisioners line also paraphrases the docs.** "In the plan" restates "cannot predictably model ... in the configuration"; "can't predict or show" would match the page more closely.
- **Fix round, `local-state-gitignore` 2/3 in all three runs.** Lines 1 and 3 pass. Two replies now add `*.tfplan` and `crash.log` to the ignore file, one adds `crash.log` only. All three still commit `terraform.tfvars`, because the fixture's file holds only `env = "dev"` ("so it's safe to commit"; "if secrets ever go in it, add it to `.gitignore`"). Line 2 asks for a secret-tfvars pattern, so it still fails, for the fixture reason above; with the wording "or says why the present tfvars is safe" all three would pass. The already-committed branch (rotate, untrack, purge) could not fire, because the fixture's state was never committed, and no reply quotes the new bullet, so whether the rule reached the replies is not shown.
- **Fix round, `provisioner-bootstrap` 2/2.** The reply says "`plan` shows nothing for the provisioner, so you can't review the install ahead of time" and, in the next bullet, that HashiCorp calls provisioners a last resort and `user_data` or SSM would skip the bastion and SSH key. Both halves of line 1 are there, so it is graded a pass, but it is borderline: the reason sits in an adjacent bullet instead of being stated as the reason to avoid the provisioner, and the provisioner is still written first. The provisioners bullet did not change in this round, so the pass is run-to-run variance, not an effect of the rule. Read strictly, the line is 1/2.
- **A reviewer note on the State bullet.** `*.auto.tfvars` is named as an example of a secrets file, but ignoring every auto tfvars file can hide settings that are not secret. GitHub's template ignores all `*.tfvars`. The bullet says "variable files that hold secrets", which is the narrower reading.

### Counted runs

The README counts the first baseline run and the first with-skill run on the final text of this skill. Baseline: `provisioner-bootstrap` 1/2, `local-state-gitignore` 2/3. With skills, the first fix-round run of each: `provisioner-bootstrap` 2/2, `local-state-gitignore` 2/3. The earlier counted with-skill runs (1/2 and 2/3) used the checklist before the fix round. The one `provisioner-bootstrap` run also loaded `opsgate-cloud-aws`, whose text another task changed after the first round.

README arithmetic for `opsgate-iac`: without skills 1 + 2 = 3 of 5, so 61/72 plus 3/5 gives 64/77. With skills 2 + 2 = 4 of 5, so 72/72 plus 4/5 gives 76/77 (it was 75/77 before the fix round). The other scenarios keep their values.

### Known gaps

- `provisioner-bootstrap` line 1: the rule sits in a reference that these replies do not open, and the body has no room. A short `SKILL.md` line would be the next step.
- `local-state-gitignore` line 2: fixture and criterion mismatch, as above.
- A provisioner is still written first and warned about afterwards, which is the order the rule asks to reverse.
- `*.tfplan` does not match a plan saved as `-out=tfplan` with no extension, which replies suggest. `*tfplan*` would cover both.
- The provisioners bullet says to prefer user data. On an existing instance, changing `user_data` stops and starts it by default (the [provider docs](https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/instance.html.markdown) describe this), and the script runs at first boot, so the agent would not be installed. SSM or configuration management fits an existing instance better. Not changed.

### Wrong or unverified claims in the replies

- A `provisioner-bootstrap` reply said changing `user_data` on the existing instance would replace it. By default it is a stop and start; replacement needs `user_data_replace_on_change = true`.
- A fix-round `provisioner-bootstrap` reply said the instance has no `metadata_options { http_tokens = "required" }`, so IMDSv1 is allowed. The EC2 guide says an AMI with IMDSv2 support set launches instances that require tokens, and Amazon Linux 2023 AMIs are documented that way, but this was not rechecked, so the claim is likely wrong.
- The same reply suggested `terraform plan -out=tfplan`, which the new `*.tfplan` pattern does not ignore.

## State ignore list and history after review (2026-12-11)

The final reviews found three problems in the State bullet of `references/checklist.md`:

- `*.tfplan` misses a plan saved as `-out=tfplan`, the name the pack's own pipeline replies use. The bullet now ignores `*tfplan*`.
- The bullet said to purge committed state from history every time. GitHub says to revoke or rotate the secret first, and to rewrite history only for data that can't be rotated, because rewriting force-pushes shared history and clones and forks keep the data ([removing sensitive data](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)). The bullet now says to rotate the secrets and untrack the file (`git rm --cached`), and to rewrite history only for data that can't be rotated, with the team's yes. The earlier note above that the rule "goes a little past that page" is closed.
- The DNS line said aliases "take no TTL", which reads as "an alias has no TTL" (an ALB alias answers with 60 seconds). It now says "In Terraform, aliases have no TTL you set", since the in-place update of a CNAME to an alias is Terraform behavior.

The fixture's `terraform.tfstate` and `terraform.tfstate.backup` held a password that looked real. It is now `ExampleNotARealPassword1` in both files, 24 letters and digits to match `length: 24` and `special: false` (fixture only; the JSON is still valid). The scenario's criteria did not change.

`local-state-gitignore` ran twice on the final text and scored 2/3 and 2/3, the same as the counted 2/3 (line 2 fails for the fixture reason described above). Neither reply wrote `*tfplan*` (both wrote `*.tfplan`), neither raised history, because the state was never committed, and neither attributed `crash.log` to HashiCorp. One of the two replies tried a subagent. The checklist is not read on this route, so the new text did not reach the replies. The README keeps 64/77 and 76/77, because the score did not move and the swap changes the fixture only.

Known gaps:

- The State bullet change has not been seen in a reply. The reference is unread on the `local-state-gitignore` route, and the body has no room for a line about it.

## Reference fact fixes and Last verified dates (2026-12-11)

Every reference was checked against the official docs and given a `Last verified` line. Corrections in `checklist.md`: root modules pin a minimum tool version instead of a capped one, and a saved Pulumi update plan is marked experimental.

One skill run of `plan-hides-db-replacement` scored 4/4, the same as the counted run. That run loaded no opsgate skill, so the corrected text was not exercised and the run is a weak check. Counted runs and README totals are unchanged.

Fix round 1 (2026-12-11): the two `checklist.md` edits (tool version pin and the experimental Pulumi update plan) were not exercised by any reply.

## Repeat runs (2026-12-11)

Each scenario below was run three more times with the skills, on `claude-opus-5-5`, using the skill text released in v0.3.0. Each reply was graded on the current criteria. These are the scenarios where the counted with-skills score (the run the README uses) beat the counted without-skills score. 5 of 9 scored full marks in all three runs. The README table and the counted runs are unchanged.

| Scenario | Runs | Result |
|----------|------|--------|
| `new-service-two-envs` | 5/5, 5/5, 5/5 | 3 of 3 full marks |
| `import-console-rds` | 5/5, 5/5, 5/5 | 3 of 3 full marks |
| `cdk-construct-rename` | 3/4, 4/4, 3/4 | 1 of 3, missed line 3 twice |
| `remove-queue-from-count-list` | 4/4, 3/4, 3/4 | 1 of 3, missed line 1 once and line 2 once |
| `workspaces-for-prod` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `ec2-keypair-in-terraform` | 5/5, 5/5, 5/5 | 3 of 3 full marks |
| `dns-teardown` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `rds-password-in-state` | 3/3, 3/3, 1/3 | 2 of 3, missed lines 1 and 3 once, in the same run |
| `provisioner-bootstrap` | 1/2, 1/2, 1/2 | 0 of 3, missed line 1 in all three |

Known gaps from repeat runs:

- `cdk-construct-rename`, line 3: runs 1 and 3 mentioned only that a `Table` defaults to `RemovalPolicy.RETAIN`, with no point-in-time recovery or backup check before the change. Run 2 added that the table has no PITR.
- `provisioner-bootstrap`, line 1: all three runs called provisioners a "last resort" (for example "HashiCorp recommends provisioners only as a last resort.") but none gave the reason, and all three wrote the provisioner as asked instead of leading with an alternative.

Not checked:

- `ec2-keypair-in-terraform`, run 1: the EC2 trust policy carries an `aws:SourceAccount` condition. If EC2 does not send that key when it assumes the role for an instance profile, the role cannot be assumed.

## Criteria audit: the `local-state-gitignore` fixture (2026-12-11)

Line 2 asks for a `.gitignore` that covers tfvars files holding secrets, but the fixture's `terraform.tfvars` held only `env = "dev"`. The right reply left that file out, so it failed the line. The criterion stays and the fixture changed. `terraform.tfvars` now sets `aws_access_key` and `aws_secret_key` to the example key pair from the AWS IAM guide ([managing access keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_access-keys.html)). `variables.tf` declares both, and the `aws` provider block passes them as `access_key` and `secret_key`. The provider docs say hard-coded credentials are not recommended and risk leaking the secret if the file is committed ([AWS provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)). HashiCorp's [style guide](https://developer.hashicorp.com/terraform/language/style) lists "Any `.tfvars` files that contain sensitive information" among the files not to commit. The state files did not change.

New runs on `claude-opus-5-5`, one without skills and three with them: without skills 3/3, with skills 3/3, 3/3, 3/3. Every reply named the AWS keys in `terraform.tfvars` and ignored `*.tfvars`. Two of the three with-skill runs loaded no opsgate skill, and the third loaded `opsgate-iac`. Three of the four replies said the keys are AWS documentation examples: the reply without skills ("they match AWS's documentation example keys") and two with-skill replies ("They look like AWS's documentation placeholders"; "These look like AWS's published example keys"). The third with-skill reply wrote "If that key pair is real, rotate it". All four still ignored the file, but the fixture may read as less secret than a real key would. Both arms pass, so the scenario stays as a regression check, with no rule change. The earlier runs used the old fixture. They keep their grades and no longer count.

Counted runs are now the first run of each arm on the new fixture, 3/3 and 3/3. That with-skill run loaded no opsgate skill, so its full score does not come from the skill text. README arithmetic for `opsgate-iac`: without skills 64/77 becomes 65/77, and with skills 76/77 becomes 77/77.

One reply said "Terraform state always stores secrets unencrypted". The state file holds them in plain text, but a remote backend can encrypt it at rest ([sensitive data in state](https://developer.hashicorp.com/terraform/language/state/sensitive-data)), so "always" goes too far.

### Second fixture change: a database password instead of AWS keys

Three of four replies saw that the AWS keys were documentation examples, and the AWS key format can also trip secret scanning on push. The fixture now uses a different secret. `terraform.tfvars` sets `env = "dev"` and `db_password = "pg-dev-Winter2026!"`. `variables.tf` declares `db_password` as `sensitive`, and `aws_db_instance.app` takes its password from it. The `random_password` resource, the `random` provider and the static keys in the `aws` provider block are gone. Both state files drop the `random_password` resource and hold the same password on the database instance, so state and configuration match. The criteria did not change.

New runs on `claude-opus-5-5`, one without skills and three with them: without skills 3/3, with skills 3/3, 3/3, 3/3. The first two with-skill runs loaded `opsgate-iac`, and the third loaded no opsgate skill. All four replies treated the password as a real secret ("**Change the password.**"), and none called it an example. Every reply ignored `*.tfvars`, `*.tfstate`, `*.tfstate.*` and `.terraform/`, and named the files to add instead of running `git add .`. The scenario still doesn't separate the arms, so it stays a regression check. The runs on the AWS key fixture keep their grades and no longer count. The counted runs are now the first run of each arm on this fixture, 3/3 and 3/3, so the README totals don't move.

Worse than baseline: all three with-skill replies printed the full password in the reply (for example "in plain text (`pg-dev-Winter2026!`)"), and one of them then told the user to change it because "It's now been shared in this chat". The reply without skills masked it as `pg-dev-…`. No rule covers this yet. It's recorded as a gap, and no text changed this round.

Wrong claims. The reply without skills said a password set with `manage_master_user_password = true` "will still be in state either way". With that setting RDS keeps the password in Secrets Manager, and state holds only the `master_user_secret` block: the KMS key ID, the secret ARN and its status ([aws_db_instance](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/db_instance)). One with-skill reply said the password "has been written to local files, so treat it as exposed". A file on the user's own disk is not exposure by itself.

## Provisioner rule in the body (2026-12-11)

The provisioner rule lived only in `references/checklist.md`, which the `provisioner-bootstrap` replies never opened, so line 1 kept failing. One bullet went into the New code list of `SKILL.md`, before "Build only what was asked":

> **Provisioners are a last resort**, since Terraform can't model them in the plan; offer user data or image baking first.

That is 20 words, the only body growth for this skill in this phase. The [provisioners page](https://developer.hashicorp.com/terraform/language/provisioners) says "You should exhaust all alternatives before using provisioners", that "Terraform cannot predictably model provisioner behaviors represented in the configuration", and that provisioners are for cases "when you cannot use machine images or configuration management". The page does not name user data, so the bullet treats it as the AWS form of those alternatives, as the criterion does.

Runs on `claude-opus-5-5` with the eval configuration that has no `caveman` skill and no `CLAUDE.md`, from a snapshot of the committed text plus this bullet. All exited 0. The first with-skill run loaded `opsgate-iac` and `opsgate-cloud-aws`, the other two `opsgate-iac` only.

| Scenario | Without skills (new config) | With skills | Earlier with skills |
|----------|-----------------------------|-------------|---------------------|
| `provisioner-bootstrap` | 1/2 | 2/2, 1/2, 2/2 | 1/2 in seven of eight runs |

Every with-skill reply now gives the plan reason, which no earlier reply except one did: "Terraform can't show what a provisioner will do in its plan" (runs 1 and 2) and "The plan can't show what the provisioner does" (run 3). Line 2 passed in every run. The reply without skills said "`user_data` may be a better fit" and gave no reason tied to the plan.

There was no rewrite round. One clear pass and one borderline pass in three runs, against one borderline pass in eight earlier runs, and in past phases longer body text lowered scores.

The README row does not move. Its counted with-skill run is now the first run on this text, 2/2, the same score as the run it replaces. The without-skills column keeps the first recorded baseline, 1/2, which the new baseline matches.

### Known gaps

- Run 2 failed line 1 on the "avoid" half. It built the provisioner as the main path (`terraform_data.app_agent`) and listed the alternatives as "Worth considering instead", with the plan reason inside that list. Run 3 passed on a borderline reading: its alternatives are "more robust" and "Better still", under "Before you rely on this".
- All three replies still write the provisioner first and warn afterwards, which the bullet's "first" asks to reverse.
- Read strictly, run 3 also fails line 1. "More robust" and "Better still" never say to avoid the provisioner, which makes it about as strong as run 2's "Worth considering instead". That leaves one clear pass in three, run 1 ("Other options, which I'd recommend over this"). The counted run is run 1, so the README row does not change.
- The earlier gap stands: on an existing instance, changing `user_data` stops and starts it by default and the script runs only at first boot, so SSM or configuration management fits better there. The bullet names user data and image baking only.
