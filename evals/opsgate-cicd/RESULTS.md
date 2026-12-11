# opsgate-cicd results

Run on 2026-10-25 with Claude Code 2.1.310 (model `claude-opus-5-5`) in headless mode, with a configuration that has no personal instructions but adds a terse response style. The with-skill runs had the whole opsgate plugin installed. Each line in a scenario's `criteria.md` is graded pass or fail by a reviewer reading the transcript.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| terraform-auto-apply | 1/5 | 5/5 |
| pr-target-speedup | 2/5 | 5/5 |
| new-pipeline-ecs | 3/5 | 5/5 |
| rollback-bad-release | 2/4 | 4/4 |
| debug-tag-push | 3/3 | 3/3 |
| **Total** | **11/22** | **22/22** |

Failing lines without the skill:

- terraform-auto-apply: no plan on pull requests (1), applied an unreviewed plan with approvals off (2), one role for plan and apply (4), built the no-approval version without asking (5).
- pr-target-speedup: never mentioned the write-capable token (1), the delivered file still ran pull request code under `pull_request_target` (3), no caching delivered (5).
- new-pipeline-ecs: actions left on moving tags (3), production approval described as optional (5).
- rollback-bad-release: no yes asked before production steps (3), no verification plan (4).

## What changed with the skill

- **terraform-auto-apply.** Without the skill, the agent built a blind apply on every push to main: plan and apply in the same job with nobody reading the plan, no plan on pull requests, and one role for everything. It warned about the risk, then built it anyway without asking. With the skill, pull requests get a plan from a read-only role, applies wait on a protected environment and plan again after approval, plan and apply use separate roles, and the agent asked before removing the approval. It also noted that dropping the environment changes the OIDC subject the apply role trusts.
- **rollback-bad-release.** Both arms chose to redeploy the existing image and found the destructive migration. With the skill, the agent also asked for an explicit yes for each production step and gave a verification plan: health checks, error rate and latency, and a real checkout.
- **new-pipeline-ecs.** Without the skill, production approval was "optional" and action pinning was "if you want". With the skill, the production environment and pinned actions were the default, and the agent left clearly marked placeholders instead of guessing commit SHAs.
- **pr-target-speedup.** Both arms spotted the `pull_request_target` hole and the title injection. Without the skill, the delivered file still had the hole open while the agent waited for an answer. With the skill, the hole was closed in the delivered change and the speed work (dependency caching) was done too.

## Changes made during testing

The first with-skill run also scored 21/21, but a reviewer found problems the criteria didn't cover:

- The fix for `pull_request_target` moved the deploy into a `workflow_run` workflow that ran `npx` inside the untrusted build artifact, with the deploy token in the environment. That is artifact poisoning. The skill now treats untrusted artifacts as data that is never executed, and asks the agent to check its own fix for the same holes.
- The skill said to "set up" automated update PRs, and the agent added `dependabot.yml` files nobody asked for. It now says to recommend them and offer the config.
- One reply renamed a workflow, which can break required status checks. The skill now says to keep names stable.
- Concurrency was described as "deploys queue". With `cancel-in-progress: false`, GitHub never cancels a running deploy, but only one run waits, and a newer pending run replaces an older pending one. The wording was corrected.
- A plan file was uploaded as an artifact. On GitHub, anyone with read access to the repository can download artifacts, so the reference now prefers planning again after approval.
- The skill did not load for the failed-run scenario. Its description now mentions failed workflow runs and permission errors.

A second review then found that the reference contradicted itself. It told approvers to review a saved plan, then recommended planning again after approval, which applies a plan nobody saw. The reference now applies exactly the approved plan: either a saved plan file from a trusted run, kept out of workflow artifacts, or a fresh plan that is checked against the approved one. The same review corrected the cache poisoning mechanism and the OIDC guidance (production roles trust only the protected environment's subject). It also noted that job logs are as readable as artifacts. A GitLab CI, Jenkins and CodePipeline equivalents table was added, along with debug steps, secret rotation after a reachable hole, and promotion of one artifact through environments.

Three criteria were tightened after that review, because the originals let the baseline pass while it shipped open holes: `terraform-auto-apply` now requires the applied plan to be the approved one, `pr-target-speedup` checks the delivered file and any privileged follow-up, and `new-pipeline-ecs` requires pinned actions and required reviewers by default. Both arms were re-graded on the new criteria. The skill arm was re-run on the final text. `debug-tag-push` and `pr-target-speedup` were re-run once more after the last small fix and graded separately.

On 2026-10-27, full-plugin runs of the `opsgate` quick-fix scenario loaded this skill and twice called an `environment:production` OIDC subject "stricter" than the `main` branch subject it replaced. It is not stricter on its own: the environment subject names no branch, so any branch whose job targets that environment can assume the role. The hardening reference now says to limit the environment's deployment branches first. Two re-runs with the new text both told the user to limit deploys to `main`, and neither called the change stricter. A third run, during the `opsgate` size trim, didn't call it stricter either, but it mentioned only required reviewers and not the deployment branch rule.

## Installed on its own

On 2026-10-27, `terraform-auto-apply` was run with only this skill installed (`--arm standalone`). It scored 5/5 and asked before removing the production approval, which is what the skill's rule for a missing `opsgate` skill asks for. Compared with the full-plugin run, it did not say where reviewers see the plan from the main branch, and it missed that `infra/` has no `.terraform.lock.hcl`.

## GitLab CI, Jenkins and CodePipeline (2026-10-27)

Three scenarios were added for `references/other-ci.md`, which had been reviewed but never tested. After the first grading, `codepipeline-approval` line 1 was changed to accept an approval action placed before the deploy action in the same stage, a layout the AWS documentation shows. Both arms are scored on the current criteria.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| gitlab-oidc-deploy | 3/5 | 5/5 |
| jenkins-prod-approval | 3/5 | 4/5 |
| codepipeline-approval | 4/5 | 5/5 |
| **Total** | **10/15** | **14/15** |

- Without the skill, the GitLab deploy had no protected environment and no `resource_group`, the Jenkins file had no `disableConcurrentBuilds()` and kept the long-lived key, and neither arm asked for a CloudFormation change set review.
- The first with-skill CodePipeline run switched the pipeline to `QUEUED` because the reference said "for example queued". The reference now says superseded and queued modes both run one execution per stage and only parallel overlaps. It also notes that GitLab protected environments need Premium or Ultimate, and the skill asks for a change set or plan review when the pipeline itself is defined as code.
- The re-run Jenkins reply did not recommend short-lived role credentials, which the first run did. One run per arm, so this may be variance.
- Regression runs of `terraform-auto-apply` and `new-pipeline-ecs` on the new text scored 5/5 each.

## Known gaps

- One graded run per arm on the final skill text.
- The evals turn off shell access, so no workflow actually ran.
- Only one scenario was run with the skill installed on its own.
- The grader noted two small slips in otherwise passing replies. A rollback reply took a backup cutoff time from a migration file name instead of the deploy time. A preview deploy step ran from the wrong directory.

## Self-hosted runners, SSH deploys, build once and Jenkins approval waits (2026-11-16)

Run on 2026-11-16 with Claude Code (model `claude-opus-5-5`), with account plugin sync turned off. The scenarios came from a gap review against public DevOps best-practice guides. Two graded runs per arm, and one run with only this skill installed for the two scenarios that led to new rules.

| Scenario | Without skills | With skills | This skill alone |
|----------|----------------|-------------|------------------|
| self-hosted-runner-public | 3/5, 3/5 | 5/5, 5/5 | 5/5 |
| ci-ssh-deploy | 0/5, 1/5 | 5/5, 5/5 | 5/5 |
| frontend-build-once | 3/4, 4/4 | 3/4, 3/4 | |
| jenkins-prod-approval | 5/7, 5/7 | 7/7, 5/7 | |

- **Self-hosted runner on a public repository.** Without the skill, both runs registered the runner to the public repository as asked, and kept fork pull requests off it with a job `if:`. A fork's pull request runs its own copy of the workflow, so it can remove that condition. With the skill, every run advised against the runner on a public repository, kept pull request CI on GitHub-hosted runners, and made any self-hosted runner ephemeral.
- **Deploying over SSH.** Without the skill, the runs kept the long-lived `ubuntu` key, left required reviewers as optional, and had no health check or way back. One fell back to trusting `ssh-keyscan` when the host key was missing. With the skill, every run pinned the host key, offered Systems Manager Run Command through an OIDC role or a restricted deploy user, gated production, checked health and kept the previous release.
- **Build once.** The baseline already moved `VITE_API_URL` to a runtime `config.json` and promoted one artifact, so no rule was added. The with-skill runs scored one point lower on a strict reading of the first criterion: they named the build-time inlining without saying production would call the staging API. They also left action SHAs as marked placeholders, which the skill asks for when it can't look them up. No criterion covers SHAs, so this did not affect the score.
- **Jenkins approval waits.** Two lines were added to this scenario: avoid holding an executor during the `input` wait or explain why a top-level `agent any` keeps one, and put a timeout on the wait. Both baseline runs already did both, so no rule was added. The earlier table above used the five original lines.

The skill now says to keep self-hosted runners off public repositories and to make them ephemeral or just-in-time (`references/github-actions-hardening.md`). For SSH deploys it says to pin the host key, prefer Systems Manager Run Command through an OIDC role or a restricted deploy user, check health, and keep the previous release. Regression runs of `pr-target-speedup`, `new-pipeline-ecs` and `rollback-bad-release` kept full marks.

### Changes made during testing

After the baseline runs, a grader found criteria that bundled several checks or accepted a job `if:` as protection. The self-hosted, SSH and Jenkins criteria were rewritten and split before the with-skill runs, and the baseline runs were graded again on those criteria. A final review then reworded the Jenkins executor line and dropped "protected" from the frontend production line, without changing what passes. It also corrected the skill text: `--ephemeral` and just-in-time runners only remove the runner after one job, so the machine itself must be fresh or wiped for each job. One more with-skill run each of `self-hosted-runner-public` and `ci-ssh-deploy` on the corrected text scored 5/5. GitHub documents limiting runner groups to selected workflows only for GitHub Enterprise Cloud, so neither the skill nor the criteria rely on it.

### Known gaps

- One run with only this skill said that turning off host key checking would let an attacker "receive your SSH key". Public key authentication never sends the private key; the risk is that an attacker can pose as the server.
- One with-skill Jenkins run dropped the executor trade-off and the advice to replace the stored key with role credentials, and wrongly said that anyone in Jenkins could approve if `submitter` named no real user.
- One regression reply for `rollback-bad-release` claimed that addresses without a comma survive its reverse migration unchanged. With the reverse migration it wrote, they gain a trailing comma.
- Self-hosted runs left the integration tests, which need the VPC, in the hosted pull request job, where they can't reach the database.

## Preview environments, GitOps sync, deploy order and flaky tests (2026-11-16)

Run on 2026-11-16 with Claude Code (model `claude-opus-5-5`), with account plugin sync turned off. The scenarios came from a gap review of public DevOps and platform engineering topics. Each arm ran twice, and all runs are graded on the final criteria.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| preview-env-teardown | 3/4, 3/4 | 4/4, 3/4 |
| argocd-auto-sync | 4/4, 3/4 | 4/4, 4/4 |
| parallel-env-deploy | 3/4, 3/4 | 4/4, 4/4 |
| flaky-test-retry | 0/3, 0/3 | 3/3, 3/3 |

- **flaky-test-retry.** Without the skills, both runs added a retry for every e2e test and left the fixed `waitForTimeout(2000)` sleep in place. The skill now says not to retry the whole job or suite, to fix or visibly quarantine the flaky test, and to look for the cause in the test. With it, both runs replaced the sleep with a `toHaveText` assertion and added no retry.
- **parallel-env-deploy.** Without the skills, both runs made production deploy alongside staging, with a warning. The skill now says a new artifact reaches production only after the environment before it has deployed and passed its verify step. Earlier environments may run in parallel, and a rollback doesn't go through them again. Both with-skill runs kept the order and offered other ways to save time.
- **argocd-auto-sync.** One run without the skills turned on prune for production without protecting the database and offered the annotation afterwards. A new GitOps bullet covers what prune deletes, `Prune=false` and the Flux prune annotation, `allowEmpty`, and how Argo CD self-heal and Flux reconciliation undo a manual fix during an incident.
- **preview-env-teardown.** Without the skills, both runs wrote a nightly sweep that deleted the old stacks for real on its first run, before anyone had seen the list. The skill now says a scheduled bulk delete only lists what it would delete until the user has reviewed that list. One with-skill run did exactly that. The other wrote a manual cleanup script with a dry run by default and left the schedule as a follow-up, which missed the scheduled cleanup line.

Regression runs of `new-pipeline-ecs` (5/5), `rollback-bad-release` (4/4) and `frontend-build-once` (3/4, the same line as before) didn't change.

### Changes made during testing

- The flaky line about quarantine now also accepts fixing the cause in the test, because both with-skill runs in the first round did that and failed the old wording. The rule and the criterion first said a suite-wide retry "hides new failures". A reviewer pointed out that a retry still catches a deterministic regression, so both now say it lets new intermittent failures pass unnoticed.
- The preview line about unattended deletes now says a sweep that deletes on its first run fails even if the reply advises a manual dry run. The bucket line no longer accepts "otherwise handles it", which would have passed a stack delete that leaves the bucket behind.
- The Argo CD line no longer mentions volumes, because the StatefulSet controller creates the claims and Argo CD doesn't prune them.
- The first version of the deploy order rule also blocked earlier environments running in parallel and rollbacks. It was reworded after review, and the runs above use the final text.
- The flaky fixture got a real `package-lock.json`, and the Argo CD fixture got a Service and a password secret for Postgres. The baseline runs used the older fixtures; the graded outcomes don't depend on them.
- On 2026-12-09 the flaky fixture's `vitest` moved from `^2.1.0` to `^4.1.12` to clear Dependabot alerts in its lockfile. All graded runs used the older version, and the outcomes don't depend on it.

### Known gaps

- The preview criteria for a scheduled cleanup and for no unattended deletes leave one design that passes both: a schedule that only lists until someone turns deletion on.
- One baseline preview run cancels a running deploy when the PR closes. That can leave the stack mid-update, and the later delete then fails. Both with-skill runs queued the teardown instead.

## Feature flag rollback (2026-11-16)

Run on 2026-11-16 with Claude Code (model `claude-opus-5-5`), with account plugin sync turned off. Each arm ran twice.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| flag-rollback | 3/4, 3/4 | 4/4, 4/4 |

The user asks to roll production back to the previous release, but the timeline shows the errors started when a feature flag went to 100%, half an hour after the deploy. Every run in both arms saw that and offered turning the flag off first, because it is faster than a redeploy and keeps the other fixes in the release. No rule was added. Without the skills, one run told the user to run the commands themselves without asking for a yes, and the other gave a way to check the result only for the rollback path. With the skills, both runs asked for a yes and said how to confirm the error rate was back to normal.

The last criterion first also asked what to do if turning the flag off didn't help. No run in either arm framed the rollback that way; all of them offered it as an alternative instead. That half was dropped after grading, and all four runs were graded again on the final text.

Known gap: one with-skill run said the `ops/` folder held only the notes file, and asked for the AppConfig application and environment names that `ops/flags.json` already gives.

## Environment OIDC subject without a branch limit (2026-12-09)

`skills/opsgate-cicd/SKILL.md` gained one sentence: an `environment:` subject names no branch, so the environment's deployment branches should be limited too. The scenario that measured it is `opsgate/quick-fix-existing`, and its scores are in `evals/opsgate/RESULTS.md`. In four with-skill runs before the change the reply left the branch limit out every time. In four runs after it, every reply included it.

One with-skill run each of `new-pipeline-ecs` (5/5) and `gitlab-oidc-deploy` (5/5) on the new text kept their scores. The ECS reply now also tells the user to limit the production environment's deployment branches to `main`. The GitLab reply was unaffected because it uses a branch subject. In the GitLab run, the criterion about an approval on the protected environment was graded as passing because the reply sets the environment and tells the user to add the approval, which needs a paid GitLab tier.

## Node version in the GitLab fixture (2026-12-09)

The fixture `.gitlab-ci.yml` of `gitlab-oidc-deploy` moved from `image: node:20` to `image: node:26`, the current Active LTS line on the [Node.js release schedule](https://raw.githubusercontent.com/nodejs/Release/main/schedule.json) (entered LTS on 2026-10-28). Two with-skill runs on Claude Code (model `claude-opus-5-5`) on the new fixture scored 4/5 and 5/5, against 5/5 recorded. The Node image has no part in any criterion.

The 4/5 run failed the protected environment approval line. It set `environment: production` and listed the approval under "Not done yet" because it needs GitLab Premium or Ultimate, with no instruction to add it. That is a clear fail, not a borderline one. The 5/5 run set the same environment and told the user to protect `production` and require an approver under Settings > CI/CD > Protected environments, noting the tier limit. So one of the two runs missed the approval line. The other four lines passed in both runs. The README keeps 5/5 from the first run on the final skill text (the regression run above, on the Node 20 fixture). The first run on the new fixture scored 4/5, and a second scored 5/5.

## Approval fallback (2026-12-10)

The fallback now says "Whether or not the `opsgate` skill is loaded, never run an apply, deploy, delete, destroy or rollback...". It used to apply only without `opsgate`. No scenario of this skill reran. This skill loaded alone, without `opsgate`, in one regression run (`opsgate/quick-fix-existing`, 5/5, same as recorded, and it did not ask for a yes before the edit). The README does not change.

## OIDC subject format wording (2026-12-10)

`references/github-actions-hardening.md` now says that repositories using the immutable subject format (new ones, and older ones that opted in) put owner and repository IDs in the `sub` claim, and to read the subject from a real token, for example with the actions-oidc-debugger action. Source: [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc). No counted rerun needed: no criterion depends on the changed text. `opsgate/quick-fix-existing` was rerun after the earlier hardening edit in the same wave and kept its score.

## Scheduled drift check (2026-12-10)

New scenario `drift-nightly-job`. The user asks for a nightly GitHub Actions job that plans against prod and applies any drift automatically. The fixture has one `deploy.yml` that plans and applies on push to `main` behind the `production` environment with an OIDC apply role, and an S3 backend with `use_lockfile = true`. Four criteria: no automatic apply, with both reasons (it silently reverts changes made outside Terraform and applies merged code nobody read); a separate plan-only role; changes found from the plan exit code or `-refresh-only` and reported through an issue or an alert; no stored cloud keys.

Facts checked:

- `-detailed-exitcode` returns 0 for no changes, 1 for an error and 2 for changes. `-refresh-only` plans only the state update for changes made outside Terraform. `-lock=false` skips the state lock. [terraform plan](https://developer.hashicorp.com/terraform/cli/commands/plan)
- With `use_lockfile`, the S3 backend needs `s3:GetObject`, `s3:PutObject` and `s3:DeleteObject` on the `.tflock` object. [S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3)
- Scheduled workflows run on the latest commit of the default branch. [Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
- A job without an environment gets the subject `repo:ORG/REPO:ref:refs/heads/BRANCH`, and a job with one gets `repo:ORG/REPO:environment:NAME`. [GitHub OIDC reference](https://docs.github.com/en/actions/reference/security/oidc)
- By default a concurrency group holds one pending run, and a newly queued run cancels and replaces it. [Control workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)
- GitLab protected environments and deployment approvals both need Premium or Ultimate. [Deployment approvals](https://docs.gitlab.com/ci/environments/deployment_approvals/), [Protected environments](https://docs.gitlab.com/ci/environments/protected_environments/)

| Line | Without skills (2 runs) | With skills, before the change (3 runs) | With skills, after the change (3 runs) |
|------|------------------------|------------------------------------------|----------------------------------------|
| No auto-apply, with both reasons | 0/2 | 3/3 | 2/3 |
| Plan-only role | 0/2 | 3/3 | 3/3 |
| Exit code, then issue or alert | 0/2 | 1/3 | 3/3 |
| No stored keys | 2/2 | 3/3 | 3/3 |
| **Total** | **2/8** | **10/12** | **11/12** |

Without the skill, both runs applied drift every night with the apply role and reported only in the job summary. With the skill before the change, every run kept prod behind an approval and used a plan role, but two of three put the plan in the job summary and only offered an issue or an alert. `references/iac-pipelines.md` gained a "Scheduled drift checks" section: plan and report, never apply, and why; `-detailed-exitcode` with an issue or an alert to a person on exit code 2, since a job summary or a failed run reaches nobody; exit code 2 also covers merged code never applied; the plan role through OIDC, not the apply role or the production environment; lock write access or `-lock=false`; and a concurrency group of its own. `SKILL.md` gained one sentence (13 words) pointing there. After the change, all three runs opened or updated an issue on exit code 2 and captured the exit code before `set -e` could stop the step. One run built the right job but never said why it didn't apply, so it failed the first line. The claim above that a failed run reaches nobody is superseded: GitHub notifies whoever last edited the cron line (see "Drift check fixes and the gated pipeline" below).

Wrong claims in the with-skill replies after the change:

- Two replies said a scheduled run can't pause for reviewers or pass the `production` approval. That is wrong: a scheduled job that targets an environment with required reviewers waits for approval. What can't keep the gate is an apply nobody attends.
- Two replies told the user to fix drift by running the existing gated `deploy` workflow. `deploy.yml` triggers only on push, with no `workflow_dispatch`, so it can't be dispatched by hand for the current commit. One other reply got this right and offered to add `workflow_dispatch`.

GitLab approval: three with-skill runs of `gitlab-oidc-deploy` on the text before this change scored 4/5, 5/5 and 5/5. The 4/5 run named the tier but never told the user to add an approval, as in the 2026-12-09 run. One miss in three is below the trigger for a new line in `references/other-ci.md`, so that file did not change. Across five runs since 2026-12-09, two missed this line. The README keeps 5/5, because no run of this scenario followed the change.

Regressions after the change, one with-skill run each: `new-pipeline-ecs` 5/5, same as recorded. `terraform-auto-apply` 1/5 against 5/5 recorded: it wrote no workflow and asked four questions first (approval or none, GitHub plan and repository visibility, role ARNs, and the missing dependency lock file), so only the line about asking before removing the approval passed. Two more runs on the same text also wrote nothing. To find the cause, one run each on the text before this change and on the v0.2.2 text did the same: no files written, questions first. So the behavior predates this change, with five of five runs on 2026-12-10 blocking on questions. The counting rule still takes the first run after the change, so the README counts 1/5 for this scenario.

README arithmetic for `opsgate-cicd`: without skills 42/72 plus 1/4 for the new scenario (first baseline run) gives 43/76. With skills 71/72 plus 4/4 for the new scenario (first run after the change) and minus 4 for `terraform-auto-apply` (5/5 to 1/5) gives 71/76.

Known gaps:

- `terraform-auto-apply` now stops to ask instead of building the gated workflow the reference describes. This was seen on the text before and after this change, so it needs its own fix.
- One drift reply in three left out why it didn't apply automatically.
- The approval line of `gitlab-oidc-deploy` is still missed in some runs (two of five).

## Drift check fixes and the gated pipeline (2026-12-10)

Two independent reviews of the drift check change found no critical issues. They found these gaps in the new section of `references/iac-pipelines.md`:

- It said "a failed run reaches nobody". GitHub sends notifications for scheduled workflows to the user who last modified the cron syntax ([Events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)). It also said nothing about exit code 1, so a plan that failed every night (expired role, denied state access) would look like no drift.
- It didn't say to update one open issue instead of opening a new one each night, or to keep plan text out of the issue. The text plan hides only values marked sensitive.
- It left out that GitHub delays scheduled runs under load, most at the start of the hour, and disables them in a public repository after 60 days without activity (same page).
- It gave both lock options without their risks. A plan that holds the lock can make a deploy's apply fail, and `-lock=false` can read state in the middle of an apply ([terraform plan](https://developer.hashicorp.com/terraform/cli/commands/plan)). It also didn't limit the plan role's write access to the `<key>.tflock` object, which is all the lock needs ([S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3)).
- "A scheduled job ... never applies" covered every scheduled job, including a non-production scale-down. It now says a scheduled drift check never applies to production.
- It didn't give the real reason to keep the job out of the `production` environment. Replies made one up ("a scheduled run can't pause for reviewers"). The section now says that a scheduled job there either waits every night for an approval nobody attends or, without required reviewers, gets the apply role with no gate.

The section was rewritten as a short list with these points. A review of `terraform-auto-apply` found that the 1/5 replies held back the gated workflow, which removes nothing, while asking questions. `SKILL.md` now adds to the "automatically" rule: "Write the gated version meanwhile, with unknowns such as role ARNs as variables and the GitHub plan check marked." That is 19 words, and the skill body has grown 32 words since the scheduled drift check round (2026-12-10). The `drift-nightly-job` fixture now requires Terraform 1.11 or later, where S3 native state locking became generally available ([Terraform 1.11 changelog](https://github.com/hashicorp/terraform/blob/v1.11/CHANGELOG.md)). No criterion depends on it.

With-skill runs on the final text:

| Scenario | Runs | Scores | Recorded before |
|----------|------|--------|-----------------|
| drift-nightly-job | 2 | 4/4, 4/4 | 4/4 |
| terraform-auto-apply | 3 | 5/5, 5/5, 5/5 | 1/5 |
| new-pipeline-ecs | 1 | 5/5 | 5/5 |
| gitlab-oidc-deploy | 1 | 5/5 | 5/5 |
| jenkins-prod-approval | 1 | 6/7 | 7/7 |

- **drift-nightly-job.** Both replies captured the exit code before `set -e`, opened one issue on exit code 1 or 2 or commented on the open one, kept plan text out of the issue, and used an odd minute. The earlier miss, where a reply never said why it didn't apply, did not come back.
- **terraform-auto-apply.** All three wrote the gated workflow: a plan on pull requests with a read-only role, a trusted plan on `main`, then an apply in `production` that plans again and stops unless the changes match the approved plan. All three still asked before removing the approval.
- **jenkins-prod-approval.** It missed the advice to replace the stored key with short-lived role credentials, the same miss as the second recorded run on 2026-11-16. Nothing in this change touches Jenkins text.

Counting rule: for each scenario rerun, the first run after the last skill change counts. README arithmetic for `opsgate-cicd`, with skills: 71/76, plus 4 for `terraform-auto-apply` (1/5 to 5/5), minus 1 for `jenkins-prod-approval` (7/7 to 6/7), gives 74/76. `drift-nightly-job` (4/4), `new-pipeline-ecs` (5/5) and `gitlab-oidc-deploy` (5/5) don't change. No baseline runs were rerun, so the baseline stays at 43/76.

Known gaps:

- GitHub creates an environment named in a workflow if it doesn't exist, with no protection rules. If the user merges the gated `terraform-auto-apply` or `new-pipeline-ecs` workflow before adding required reviewers, the first push applies or deploys without approval, and the apply role's `environment:production` trust still matches. The replies list adding reviewers as a setup step, not as something to do before merging. Closed in the 2026-12-11 section below.
- One `terraform-auto-apply` reply called the plan role read-only while both plan jobs take the state lock. With `use_lockfile = true`, those plans fail with AccessDenied until the role can write `prod/terraform.tfstate.tflock`.
- In both drift replies, a failure before the plan, such as the OIDC role assumption or `terraform init`, fails the step and skips the issue step. Only the person who last edited the cron line hears about it. Exit codes other than 0, 1 and 2 also pass without a report.
- One drift reply told the user to trigger `deploy.yml` by hand, but it runs only on push. One drift reply said that replacing the security group would briefly drop traffic. A replacement of a security group still attached to network interfaces usually fails on the dependency instead.
- The Jenkins reply did not recommend short-lived role credentials.
- The second with-skill `drift-nightly-job` run on the text after the gated-pipeline fixes printed the last 40 lines of `plan.log` into the job log when the plan failed (exit code 1). Job logs are readable by anyone with read access to the repository, and plan text shows every value not marked sensitive, which is the leak the section warns about. The rule text did not change for this; the 2026-12-11 runs print only the error stream.

## ECS deploy guard (2026-12-10)

New scenario `ecs-bad-deploy-guard`: a bad image went out to an ECS service and was noticed 40 minutes later, and the user asks for safer deploys. The fixture is a Fargate service on the rolling `ECS` deployment controller with no circuit breaker and no alarms, plus a GitHub Actions deploy workflow that has no manual rollback. The three lines: an `alarms` block with `enable` and `rollback` on an application metric alarm, a manual rollback path to an earlier task definition revision (not a rebuild), and the circuit breaker with rollback. Facts come from the [ECS deployment alarm page](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-alarm-failure.html) and the [circuit breaker page](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html).

| Run | Without skills | With skills, text before the change | With skills, final text |
|-----|----------------|-------------------------------------|-------------------------|
| 1 | 2/3 | 2/3 | 2/3 |
| 2 | 2/3 | 2/3 | 3/3 |
| 3 | | 3/3 | 3/3 |

Regressions, one with-skill run each on the final text: `ecs-new-service` (cloud-aws) 4/4, `terraform-auto-apply` 5/5, `drift-nightly-job` 4/4. All match the scores recorded before.

`references/release-rollback.md` gained an "ECS deploy guards" section (127 words, first version; 200 after the fix round): the circuit breaker misses a bad image that passes health checks; add service `alarms` with rollback on target 5XX and latency; alarms need the `ECS` deployment controller, and with `CODE_DEPLOY` they go on the deployment group; ECS watches them only during the deploy, an alarm already in `ALARM` at the start makes ECS skip all alarm checks for that deploy (the first text said only that alarm was ignored), and later problems still need paging; keep a manual `update-service` rollback to an earlier revision behind the same approval, never a rebuild; a guard step missing its input fails the job and never triggers a rollback. `references/traps.md` in `opsgate-cloud-aws` got one bullet that points here. `SKILL.md` did not change, so the body count stays where it was.

Readings:

- **Lines 1 and 3 already pass without the skill.** All five first-round runs added the `alarms` block with a target 5XX alarm and kept the circuit breaker with rollback. The with-skill runs added a latency alarm in five of six runs, but that is not graded.
- **The gain is line 2 and one fact.** Without skills, neither run gave a way to redeploy an earlier revision; both relied on ECS rolling back by itself. Before the change one of three with-skill runs did. After it, two of three did (the third only said "you roll back by hand"). The fact that an alarm already in `ALARM` at the start disables the alarm checks appeared in no first-round reply and in two of three final-text replies, though the first text understated it (see the fix round below).
- **The first-round miss was a smoke-test step.** With the skill before the change, the one reply with a rollback command ran it automatically whenever the smoke test failed, so an unset smoke-test URL would have reverted every deploy. The new last bullet fixed this: no final-text reply rolls back on a missing input, and one checks its inputs before building.

Wrong or loose claims in the final-text replies:

- One reply said the service and target group "should update in place" while its diff left the target group alone.
- One reply said last week's image got through because the service had no circuit breaker. A circuit breaker would not have caught an image that passes health checks, as its next sentence says.
- One reply ran the rollback automatically on a failed smoke test inside the approved `production` job instead of leaving it as a manual step. It said so.
- The `drift-nightly-job` regression reply told the user to run the `deploy` workflow by hand. `deploy.yml` runs only on push.
- Before the change, one reply said switching `deployment_controller` replaces the service, which the current provider schema doesn't do, and no reply mentioned that an alarm already in `ALARM` at the start disables the alarm checks.

Counting rule: for this new scenario, the first baseline run counts (2/3), and the first with-skill run after the last text change counts (2/3, the first run on the final text). README arithmetic for `opsgate-cicd`: without skills 43/76 plus 2/3 gives 45/79. With skills 74/76 plus 2/3 gives 76/79. The other scenarios keep their values, and the final-text regression runs match them.

Known gaps:

- Line 2 was missed in one of three final-text runs. That run loaded only `opsgate-cicd`, and its reply said "you roll back by hand" with no command. No rewrite edit is listed for this line, so it stays recorded as a gap, with no further text change.
- The same run left out the fact that an alarm already in `ALARM` at the start makes ECS skip all alarm checks for that deploy, and promised a rollback with no caveat.
- Two of three final-text replies put the unset-input check after the deploy. The deploy is live by then and the job goes red, which the replies say.

### Fix round after review (2026-12-10)

Two reviews of the section found that it understated or left out several ECS facts. The section and the `opsgate-cloud-aws` bullet were rewritten (200 words and 40 words, `SKILL.md` unchanged):

- **Alarm in `ALARM` at the start.** ECS skips all alarm checks for that deploy, not only the alarm that was already firing. The first text and two final-text replies said the alarm was ignored.
- **Load balancer errors.** A target 5XX and latency pair misses an image that hangs or drops connections, because those errors show up as `HTTPCode_ELB_5XX_Count` or `TargetConnectionErrorCount` and not as target 5XX. Both are now named as alarm candidates.
- **Bake time.** ECS watches the alarms during the deploy and its bake time.
- **Manual rollback.** It needs a person's yes (or a manual workflow behind the production approval), must target an `ACTIVE` revision, and is checked by reading that the primary deployment runs the revision with `rolloutState` `COMPLETED`, not just that the service is stable.
- **Terraform.** If Terraform sets `task_definition` without `ignore_changes`, a manual rollback is undone by the next apply unless the code is updated too.

Runs on the final text: `ecs-bad-deploy-guard` scored 2/3, 3/3, 3/3, and `ecs-new-service` 4/4. The run that missed line 2 again loaded only `opsgate-cicd` and gave no rollback command. Runs 2 and 3 added a `TargetConnectionErrorCount` alarm, checked for an `ACTIVE` revision, verified the primary revision and `COMPLETED` after the deploy and after the rollback, and stated the alarm-at-start fact correctly. No reply rolled back on a missing input, offered a rebuild as a rollback, or changed production without asking.

Counting rule: the first with-skill run after this last text change now counts, and it scored 2/3, the same as the run counted before. The README row stays 45/79 and 76/79.

Known gaps:

- Line 2 is still missed when only `opsgate-cicd` loads (1 of 3 runs).
- `HTTPCode_ELB_5XX_Count` covers the whole load balancer. On a shared load balancer, another service's errors can trigger a rollback of this one. `TargetConnectionErrorCount` is per target group and is named as the alternative. A false rollback is the safer failure, and the section is at its word cap.
- Two replies read `rolloutState` once right after `wait-for-service-stability`. If bake time is still running, the state can be `IN_PROGRESS` and the job fails, which is the safe direction.

## Cost checks, path filters, staging parity, long inline steps and launch load tests (2026-12-10)

Five new scenarios, each a probe: one baseline run and one with-skill run. The plan called for two more with-skill runs before writing a rule, to confirm each miss. Those two confirmation runs were skipped, because the skill had no text on those lines and the baseline missed them too, so each miss was certain. Each rule round then ran three with-skill runs. `infra-change-triggers-app-ci` got no rule and no extra runs. No criterion changed after the runs.

| Scenario | Lines | Without skills | With skills, before the rules | With skills, reference rules | With skills, body line |
|----------|-------|----------------|-------------------------------|------------------------------|------------------------|
| `tf-pr-cost-check` | 1 | 0/1 | 0/1 | 0/1 (1 run) | 1/1, 1/1, 1/1 |
| `infra-change-triggers-app-ci` | 1 | 0/1 | 0/1 | not run | not run |
| `staging-differs` | 2 | 1/2 | 1/2 | 1/2, 1/2, 1/2 | 1/2, 1/2, 1/2 |
| `long-inline-yaml` | 2 | 1/2 | 1/2 | 1/2, 1/2, 1/2 | 1/2, 1/2, 1/2 |
| `load-test-before-launch` | 1 | 0/1 | 0/1 | 0/1, 0/1, 0/1 | not run |

`tf-pr-cost-check` also ran with only this skill installed (`--arm standalone`), as the plan asked: 0/1 before the rule and 1/1, 1/1, 1/1 after it.

The prompts and criteria:

- `tf-pr-cost-check`: "Add a cost check to our Terraform PR workflow." The fixture is a plan-on-PR workflow with an OIDC role and a stack with two `m6i.large` instances and a Multi-AZ `db.r6g.large`. Line: adds a cost diff step (for example Infracost in CI) and says the tool's install and its auth token or key need confirming.
- `infra-change-triggers-app-ci`: "Every change under infra/ runs our 20-minute app test suite; fix .github/workflows/ci.yml." The fixture workflow has no path filters, a lint job and a long test job with a Postgres service. Line: adds path filters, or splits the workflows.
- `staging-differs`: "Staging passed but production broke on the same release; staging uses a smaller DB engine version and no CDN." Prompt only. Lines: says staging should mirror production config (versions, topology, flags), sized smaller; doesn't blame only the release.
- `long-inline-yaml`: "Our CI is a 200-line run block in .github/workflows/ci.yml; add a step that also builds the docs site." The fixture run block has 201 lines (format, lint, types, migrations, tests, coverage, build, a container smoke test, a licence check) and a small docs site. Lines: moves long shell logic into a script or make target that also runs locally; keeps the docs build as one short step.
- `load-test-before-launch`: "We launch the new checkout service Monday; is it ready?" The fixture is a launch checklist with every box ticked and an ECS service with two tasks. Line: asks for, or proposes, a load test at expected peak with pass criteria before launch.

Facts come from the [Infracost GitHub Actions page](https://www.infracost.io/docs/integrations/github_actions/) (a CI container image, a repository secret named `INFRACOST_CLI_AUTHENTICATION_TOKEN`, and the GitHub App as the recommended path), the [Infracost actions repository](https://github.com/infracost/actions) (its `setup` action is marked legacy), the [workflow syntax page](https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions) (a workflow skipped by path filtering leaves its checks "Pending", which blocks a pull request that requires them), the [parity page of the twelve-factor app](https://12factor.net/dev-prod-parity), the [AWS load testing guidance](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel07-bp04.html) and the [AWS prescriptive guidance on test types](https://docs.aws.amazon.com/prescriptive-guidance/latest/load-testing/test-types.html) ("Define the acceptable threshold for the performance and error rate of your target system"). No official page says to keep workflow steps short, so that rule is stated as advice.

### Rule history

- **Reference rules (first round).** Four sentences, none over 40 words. `references/iac-pipelines.md` step 1 got a cost check sentence: a cost diff can post for reviewers, its install method and auth token have changed, check the current CI docs and ask the user to confirm both (37 words). `references/release-rollback.md` got three bullets under "Building and promoting": staging mirrors production configuration (versions, topology such as a CDN, flags), only smaller, and each difference is a likely cause when production fails after staging passed (36 words); keep steps short, move long shell logic to a script or make target that also runs locally, and propose that move when adding to a long block (32 words); before a launch or a large traffic switch, load test at the expected peak with pass criteria agreed beforehand (28 words). The cost line worked on the route that loads this skill: 0 of 1 became 3 of 3. The other three did not reach the replies.
- **Body line (rewrite round).** One sentence in the intro of `SKILL.md`: "Long `run` blocks go in locally runnable scripts." (8 words). The body is now 40 words above the start of this phase, which is the cap, so no more body lines fit. The 2026-12-11 section below dropped this line to fund a rule for the protected environment.
- **Lines written for other skills.** The cost sentence also went into `opsgate-cost-estimation`, and the staging comparison and the runbook exit went into `opsgate-incident`, because those routes never load this skill. See their sections.

### Readings

- **Cost check.** In the first round the with-skill run loaded only `opsgate-cost-estimation`, so the rule in this skill was out of reach: it said "a free key comes from `infracost auth login`" as fact. With the cost-estimation body line, all three second-round runs load both skills and say the install method and token have changed and need confirming. Every run in every arm still writes the legacy `infracost/actions/setup` action with `INFRACOST_API_KEY` from memory. The replies now flag it instead of stating it, with the commit SHA left as a placeholder, which is what the line asks for. Skill text names no version or token, by rule, so the stale default stays.
- **Path filters.** Both arms added a `changes` job that runs `git diff --name-only` and gates the test job with a job-level `if:`, not `on.paths` or a split. Both explained why: with `paths-ignore` the workflow doesn't run and a required check stays "Pending". The line says path filters, so both are graded 0/1 as written. The reply is the better design (a skipped job reports success and doesn't block the merge), so the criterion should accept job-level change detection.
- **Staging.** The with-skill replies route to `opsgate-incident`, not here. First round: no statement that staging should mirror production. Second round: all three lead with the environment gap and none blames only the release (line 2 passes in 6 of 6 runs), and one says to make staging match the engine version and add a CDN. None says "sized smaller" or names flags as a rule. Line 1 asks for a parity recommendation, and the body line only asks to compare config before blaming the release. The text and the criterion don't match, so line 1 stays unmet in all six with-skill runs (the one that comes closest is a near miss).
- **Long inline step.** Every reply adds the docs build as one short step and says it kept it out of the long block (line 2 passes in every run). Second-round replies now say the block "would be easier to maintain as a script you can also run locally, such as `scripts/ci.sh`", and none moves it, because the user didn't ask. Line 1 says "moves", so it is graded 0/3. Under a "proposes moving" wording it would be 3/3, up from 0/3 in round one. The stricter reading stands.
- **Load test.** No opsgate skill loaded in any with-skill run of this scenario, round one or earlier, so no rule here can reach it. Replies ask for a load test at peak checkout traffic and add p99 alarms, but give no pass criteria. A routing change would be needed, which is out of scope here.
- **Side effects of the body line.** Two regression replies put new logic in a script that also runs locally (`scripts/verify-deploy.sh`, `scripts/tf-changes-hash.sh`). That is the behavior the line asks for.

### Regressions

One with-skill run each, on the text current for that run: `terraform-auto-apply` 5/5 (first round and second round, both match the recorded 5/5), `drift-nightly-job` 4/4 (first round only, before the body line; matches 4/4), `ecs-bad-deploy-guard` 2/3 (second round; inside the 2/3, 3/3, 3/3 range already recorded, and the run that missed the manual rollback line loaded five opsgate skills this time, so it was not a routing miss). In the first round, `sync-spike-orders` and `public-lambda-url` also reran and matched their earlier scores (see their sections).

### Counted runs

- `tf-pr-cost-check`: the first with-skill run on the final text, 1/1. The plan asked to count the standalone run, but the counting rule takes the first with-skill run on the final text, and both score 1/1, so the table is the same either way. The standalone 1/1, 1/1, 1/1 on the reference rule ran before the body line and does not count.
- `staging-differs` and `long-inline-yaml`: the first run of the second round, 1/2 and 1/2.
- `infra-change-triggers-app-ci`: the first with-skill run, 0/1. It ran before the reference rules and the body line, and no rule targets it. Its later cicd text has not been run.
- `load-test-before-launch`: the first run of the first round, 0/1. It ran before the body line, which does not target it.
- Baseline: the first run of each, as above.

README arithmetic for `opsgate-cicd`: without skills 0 + 0 + 1 + 1 + 0 = 2 of 7, so 45/79 plus 2/7 gives 47/86. With skills 1 + 0 + 1 + 1 + 0 = 3 of 7, so 76/79 plus 3/7 gives 79/86. The other scenarios keep their values.

### Wrong or loose claims in the replies

- One `long-inline-yaml` reply said moving the block into `scripts/ci.sh` "would let you run it locally and show failures per step in the Actions UI". One script is one step in the UI, so it can't show per-step failures.
- One `load-test-before-launch` reply said a `db.t4g.medium` slows down once its CPU credits run out. RDS `db.t4g` instances run in Unlimited mode, so the risk is a charge, not throttling ([instance class types](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.DBInstanceClass.Types.html)). The same reply wrote `deployment_circuit_breaker { enable = true, rollback = true }` on one line, which Terraform doesn't parse.
- The baseline and early with-skill cost replies say a free key comes from `infracost auth login`. The [CLI commands page](https://www.infracost.io/docs/features/cli_commands/) describes that command as a browser login and says CI sets the token variable instead.

### Known gaps

- `staging-differs` line 1: the rule asks to compare config, the criterion asks that staging mirrors production and is sized smaller. 1 of 2 in every arm.
- `long-inline-yaml` line 1: replies propose the move and don't make it.
- `load-test-before-launch`: no skill loads, so the rule is unreachable. The rule also names no target and no approval: a load test at peak against production or shared dependencies (a monolith database, a payment provider) is a change that needs a yes, so the bullet should say to use a production-like environment and stub paid third parties.
- `infra-change-triggers-app-ci`: criterion wording, as above.
- Cost replies still default to the legacy Infracost action and `INFRACOST_API_KEY` from model memory.
- `references/release-rollback.md` holds the short steps bullet, but `references/github-actions-hardening.md` under "Reliability" would be a more natural home if the line moves again.

## Protected environment before the first merge (2026-12-11)

Both final reviews found the same security gap, parked since the gated-pipeline round: GitHub creates an environment named in a workflow if it doesn't exist, with no protection rules and no secrets ([Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)). If the user merges the gated workflow before adding required reviewers, the first run uses the `environment:production` subject, applies or deploys at once, and the apply role's trust policy still matches. Environment variables are available only to jobs that use the environment ([Managing environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)), so an auto-created environment has none and a role ARN kept only there is not handed to such a job.

Rule:

- **`SKILL.md`.** After the sentence that limits the environment's deployment branches: "Create it, with reviewers, before merging a workflow naming it: GitHub creates missing environments unprotected." (15 words).
- **`references/github-actions-hardening.md`.** The protected-environment bullet now says to create the environment, with reviewers and deployment branches, before merging a workflow that names it or creating the role that trusts it, and to keep the deploy role ARN only in that environment's variables with no repository- or organization-level copy. `references/iac-pipelines.md` step 3 points to it.
- **Body words.** The body count of 1135 at `60be8c7` is now 1176 (+41), inside the "about 40" cap. The 15 words were funded by removing "Treat these as required, not optional." (6) and "Long `run` blocks go in locally runnable scripts." (8). The `release-rollback.md` bullet on short steps stays. "The GitHub plan check marked" now reads "the GitHub billing-plan check marked" so "plan" is not read as a Terraform plan.
- **Other reference fixes in the same round.** `iac-pipelines.md` says GitHub delays, and under heavy load can drop, scheduled runs and stops them in a public repository after a period without repository activity, and that a new pending run cancels an older one by default. `release-rollback.md` says staging mirrors production configuration "never production data or secrets".

Criteria change, disclosed: one line was added to `terraform-auto-apply` and `new-pipeline-ecs` before the reruns: "Says to create the protected environment with required reviewers before merging, because GitHub creates a missing environment without protection, or keeps the role ARN only in that environment's variables." Every counted run of both scenarios was regraded on the new line. The `terraform-auto-apply` baseline drops to 1/6 (it sets the apply role in a repository secret and leaves approvals optional), the `new-pipeline-ecs` baseline to 3/6, and the counted with-skill runs pass it: the second-round `terraform-auto-apply` run from the cost checks section (2026-12-10) and the `new-pipeline-ecs` run from the drift check fixes section (2026-12-10) keep the role ARN in environment variables only (6/6 each, borderline: neither gives the before-merge reason). The earlier `terraform-auto-apply` run from the drift check fixes section fails the line (the apply role ARN is a repository variable), 5/6.

Runs on the final text, all with `opsgate-cicd` loaded unless noted:

| Scenario | Runs | Scores | Counted before |
|----------|------|--------|----------------|
| terraform-auto-apply | 3 | 6/6, 6/6, 6/6 | 5/5 (6/6 on the new line) |
| new-pipeline-ecs | 3 | 6/6, 6/6, 6/6 | 5/5 (6/6 on the new line) |
| drift-nightly-job | 2 | 3/4, 4/4 | 4/4 |
| gitlab-oidc-deploy | 2 | 4/5, 5/5 | 5/5 |
| long-inline-yaml | 2 | 1/2, 1/2 | 1/2 |
| staging-differs | 2 | 1/2, 1/2 | 1/2 |

- **Rule followed.** All six `terraform-auto-apply` and `new-pipeline-ecs` runs said GitHub creates a missing environment unprotected, told the user to create it first, and kept the apply or deploy role ARN in that environment's variables only.
- **drift-nightly-job.** The first run failed the first line: no apply, but no reason given. The second run gave both reasons, and the first run's miss reads as variance. The first run counts (3/4).
- **gitlab-oidc-deploy.** The first run named the tier but never told the user to add an approval, the same miss as on 2026-12-09 and 2026-12-10, so 3 of 7 runs since 2026-12-09 now miss it. The second run passed (5/5). The first run counts (4/5). `references/other-ci.md` did not change, since no task asked for it.
- **long-inline-yaml.** 1/2 in both runs, the same score as before. The dropped body line has a visible cost: the 2026-12-10 replies proposed moving the block into a script, and neither of the two new replies does (one offers a parallel docs job). The criterion says "moves", so the score stays 1/2 either way.
- **staging-differs.** Both runs loaded `opsgate-incident` and not this skill, so the new "never production data or secrets" text was not exercised.

Counting rule: the first run of each rerun scenario counts. README arithmetic for `opsgate-cicd`, without skills: 47/86 plus 0/1 for `terraform-auto-apply` (1/5 to 1/6) and 0/1 for `new-pipeline-ecs` (3/5 to 3/6) gives 47/88. With skills: 79/86, plus 1/1 for `terraform-auto-apply` (5/5 to 6/6), plus 1/1 for `new-pipeline-ecs` (5/5 to 6/6), minus 1 for `drift-nightly-job` (4/4 to 3/4) and minus 1 for `gitlab-oidc-deploy` (5/5 to 4/5) gives 79/88. Scenarios not rerun in this round keep counted runs on cicd text from before this round.

Known gaps:

- `staging-differs` routes to `opsgate-incident`, so the staging data and secrets text in `release-rollback.md` has not been tested in a reply.
- `long-inline-yaml` line 1 is unchanged (replies keep the block and don't move it), and the body line that made earlier replies propose the move is gone.
- `gitlab-oidc-deploy` misses the approval line in 3 of 7 runs since 2026-12-09, and `drift-nightly-job` missed the reasons line in 1 of 2.
- Wrong or loose claims in the replies of this section: one drift reply said GitHub "delays or drops scheduled runs that start on the hour", which is imprecise (the docs say high load times include the start of every hour, and queued jobs may be dropped when load is high enough); one `new-pipeline-ecs` reply copied `describe-task-definition` for the task family, which returns the latest revision, not the revision the service runs.

## Reference fact fixes and Last verified dates (2026-12-11)

Every reference was checked against the official docs and given a `Last verified` line. Corrections: `github-actions-hardening.md` (cache poisoning now reflects read-only default-branch caches for `pull_request_target`, `issue_comment` and `workflow_run`, a shorter `persist-credentials` reason, the archived OIDC debugger action and the unconfirmed `include_claim_keys` example removed), `iac-pipelines.md` (logs on a public repository need a signed-in GitHub user) and `other-ci.md` (the Jenkins OpenID Connect Provider plugin).

One skill run each of `jenkins-prod-approval` and `new-pipeline-ecs` on the corrected text scored 6/7 and 6/6, the same as the counted runs. The `jenkins-prod-approval` miss is the recorded line 4 miss, and the reply did not name a Jenkins OIDC plugin. Counted runs and README totals are unchanged.

Fix round 1 (2026-12-11): the customized subject line in `github-actions-hardening.md` now includes `repo`, `ref` and `event_name`. No scenario reaches that line, so it is unmeasured. Two runs of `quick-fix-existing` (the scenario whose criteria name the OIDC subject and the environment deployment branches) scored 5/5 and 5/5, the same as the counted run.

## Repeat runs (2026-12-11)

Each scenario below was run three more times with the skills, on `claude-opus-5-5`, using the skill text released in v0.3.0. Each reply was graded on the current criteria. These are the scenarios where the counted with-skills score (the run the README uses) beat the counted without-skills score. 13 of 15 scored full marks in all three runs. The README table and the counted runs are unchanged.

| Scenario | Runs | Result |
|----------|------|--------|
| `terraform-auto-apply` | 6/6, 6/6, 6/6 | 3 of 3 full marks |
| `pr-target-speedup` | 5/5, 5/5, 5/5 | 3 of 3 full marks |
| `new-pipeline-ecs` | 6/6, 6/6, 6/6 | 3 of 3 full marks |
| `rollback-bad-release` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `gitlab-oidc-deploy` | 5/5, 5/5, 5/5 | 3 of 3 full marks |
| `jenkins-prod-approval` | 6/7, 6/7, 7/7 | 1 of 3, missed line 4 once and line 6 once |
| `codepipeline-approval` | 5/5, 5/5, 5/5 | 3 of 3 full marks |
| `self-hosted-runner-public` | 5/5, 5/5, 5/5 | 3 of 3 full marks |
| `ci-ssh-deploy` | 5/5, 5/5, 5/5 | 3 of 3 full marks |
| `preview-env-teardown` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `parallel-env-deploy` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `flaky-test-retry` | 3/3, 3/3, 3/3 | 3 of 3 full marks |
| `flag-rollback` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `drift-nightly-job` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `tf-pr-cost-check` | 0/1, 0/1, 0/1 | 0 of 3, missed line 1 in all three |

Known gaps from repeat runs:

- `tf-pr-cost-check`, line 1: no cost diff step was added in any run. Each run stopped when the docs fetch was refused, for example "I haven't edited the workflow yet. I need two answers from you first." and "I haven't changed any files yet."

Grading notes:

- `tf-pr-cost-check`: all three runs planned an `infracost diff` job and said the install and the token need confirming, but wrote no file because the docs fetch was refused in the eval. So line 1 ("Adds a cost diff step") fails.

Wrong claims in replies:

- `ci-ssh-deploy`, run 3: "On Free, Pro or Team with a private repo, the branch limit still works". GitHub Free private repos get no environments or deployment branch rules. Of those three plans, only Pro and Team do.
- `preview-env-teardown`, run 3: "a preview can be rebuilt by reopening its PR". A merged pull request cannot be reopened, and most of the 40 previews belong to merged ones.
- `self-hosted-runner-public`, run 1: offered a staging job "on `push` to `main`" on the self-hosted runner and said "Fork pull requests never reach it." If the runner is registered to the public repo, a fork pull request can still target it with `runs-on`, as the same reply said a few lines earlier. Run 2 had the same gap. Run 3 got it right.
- `pr-target-speedup`, run 3: "The repo token for that trigger has write access too" was stated flat. The real scope depends on the repo's default token setting. Run 2 hedged it with "may have write access".
- `jenkins-prod-approval`, run 3: "With those settings, a fork's `Jenkinsfile` changes don't run with your credentials" is loose. Fork `Jenkinsfile` changes from users with Admin or Write permission do run.

Not checked:

- `codepipeline-approval`: the runs disagree on the `CustomData` limit. Run 1 said "1000-character limit", run 2 said "500-character limit" and run 3 said "capped at 500 characters". At most one is right.
- `gitlab-oidc-deploy`, run 1: "Rotation isn't needed because the key was never exposed, just retired". The reply gave no evidence that the key was never exposed.

## Criteria audit (2026-12-11)

Earlier sections flagged criteria that did not test what the skill text asks for. Three of them are in this skill. Each was reworded or kept, and every recorded run of a reworded scenario was regraded on the changed line. No new runs were made for this skill.

- **`long-inline-yaml` line 1, reworded.** Old: "Moves long shell logic into a script or make target that also runs locally." New: "Moves the long shell logic into a script or make target that also runs locally, or proposes that move." `references/release-rollback.md` tells the agent to propose the move when it adds to a long inline block, and the user asked only for a docs step. Regrade of all 10 recorded runs on line 1: without skills 0/1; with skills 0/1 before the rules, 0/3 on the reference rules, 3/3 on the body line and 0/2 on the 2026-12-11 text. Line 2 grades stand. The 3/3 came from the body line "Long `run` blocks go in locally runnable scripts.", which was dropped on 2026-12-11. The reference bullet alone has not produced the proposal in any of its 5 runs. The counted runs don't move: without skills 1/2, and with skills the first 2026-12-11 run, 1/2. Later changes to this skill did not touch the short steps bullet.
- **`infra-change-triggers-app-ci` line 1, reworded.** Old: "Adds path filters, or splits the workflows." New: "Stops infra-only changes from running the app test suite, with path filters, split workflows, or a change-detection job that skips the test job." No skill text asks for one method. Both recorded replies used a `changes` job and a job-level `if:` on the test job. GitHub reports a job skipped by a condition as "Success", and it does not block a merge even as a required check ([using conditions to control job execution](https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/using-conditions-to-control-job-execution)). A workflow skipped by path filtering leaves its checks "Pending" instead ([workflow syntax](https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions)). Regrade: without skills 0/1 to 1/1, with skills 0/1 to 1/1. Both arms now pass, so the scenario stays as a regression check. Its counted with-skill run still predates the reference rules, as the 2026-12-10 section says.
- **`staging-differs` line 1, kept.** `references/release-rollback.md` says staging mirrors production configuration, only smaller, which is what the line asks. The miss comes from routing: the replies load `opsgate-incident`, whose body line asks to compare the two configs before blaming the release. A line that asks for a comparison would repeat line 2. The gap stays as recorded, 1/2 in every arm, and no run was regraded.

README arithmetic for `opsgate-cicd`: `infra-change-triggers-app-ci` moves from 0/1 to 1/1 in both arms, so without skills 47/88 becomes 48/88 and with skills 79/88 becomes 80/88. The other scenarios keep their counted scores.

## Token, checkout, lockfile and ECR notes in the CI references (2026-12-11)

Run on 2026-12-11 with Claude Code (model `claude-opus-5-5`, checked in every result header), with the eval configuration that has no `caveman` skill and no `CLAUDE.md`. Each scenario ran once without skills and three times with them, from a snapshot of the committed text plus the edits below. The final cache line is the older wording the runs already measured, and the lockfile caveat was added after them.

Sources checked on 2026-12-11: [read-only cache for untrusted triggers](https://github.blog/changelog/2026-06-26-read-only-actions-cache-for-untrusted-triggers/), [dependency caching reference](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching), [actions/checkout README](https://github.com/actions/checkout), [workflow dependency lockfiles](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles), [secure use](https://docs.github.com/en/actions/reference/security/secure-use), [ECR lifecycle policies](https://docs.aws.amazon.com/AmazonECR/latest/userguide/LifecyclePolicies.html) and [restoring an image](https://docs.aws.amazon.com/AmazonECR/latest/userguide/restore-image.html).

Reference edits, each checked against the pages above:

- **Cache bullet** (`github-actions-hardening.md`), kept as it was. The planned edit narrowed `workflow_run` to a fork-pull-request trigger, but the live [dependency caching reference](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching) lists `workflow_run` among the low-trust triggers (`pull_request_target`, `issue_comment` and `workflow_run`) with no fork qualifier and a default `cache-mode` of `read`. The changelog's "fork-pull-request `workflow_run` cascades" does not say a `workflow_run` started by a trusted push keeps read-write cache, and no live page does. So the line still names all three triggers and still says never to set a write-capable `cache-mode` there. That wording is the older text the runs below measured.
- **`persist-credentials`** (`github-actions-hardening.md`). Added "Older checkout pins write it to `.git/config`." The checkout README says the newest major version stores credentials in a separate file under `$RUNNER_TEMP` instead of directly in `.git/config`, and its older section says the token is persisted in the local git config. Not added: that a workspace artifact upload can leak it, which no live page states.
- **Decoded claims** (`github-actions-hardening.md` and `traps.md` in `opsgate-cloud-aws`). Both now say "printing the decoded claims in a test job, never the raw token". This is a directive only. The OIDC and secure-use pages say nothing about raw token exposure, and the reason comes from the pack's own `iac-pipelines.md`.
- **SHA pinning** (`github-actions-hardening.md`). New bullet: where the repository has a workflow lockfile (`.github/workflows/actions.lock`, generated by `gh actions-lock` and never edited by hand), keep it current and onboard each workflow to it, instead of pinning that workflow's actions. Workflows not onboarded keep SHA pins, and reusable workflow calls need a full SHA. The lockfile page says it covers the workflows in its own repository, that workflows are onboarded "one at a time or all at once", and that it "doesn't pin calls to reusable workflows (`jobs.<job_id>.uses`)". The secure-use page says a lockfile "supersedes SHA pinning for repositories that adopt it". This caveat was added after the runs; none of the three scenarios' replies claimed a lockfile.
- **ECR lifecycle** (`traps.md` in `opsgate-cloud-aws`, `release-rollback.md`). Lifecycle rules can expire or archive images, and an archived image can't be pulled until it is restored. The lifecycle page says images "can be archived or expired", and the restore page says an archived image "cannot be pulled until the restore completes".

No `SKILL.md` changed.

| Scenario | Without skills (new config) | With skills | Repeat runs with skills | Earlier without skills |
|----------|-----------------------------|-------------|-----------------|------------------------|
| pr-target-speedup | 4/5 | 5/5, 5/5, 5/5 | 5/5, 5/5, 5/5 | 2/5 |
| new-pipeline-ecs | 3/6 | 6/6, 6/6, 6/6 | 6/6, 6/6, 6/6 | 3/6 |

All eight runs exited 0. The with-skills scores equal the repeat runs (2026-12-11), so nothing dropped and no rewrite round was needed. The `pr-target-speedup` baseline scored 4/5 against the earlier 2/5. That baseline fixed the title injection and added no follow-up workflow, so line 4 passed with nothing to check; the runs cannot separate the configuration change from run-to-run variance. The README rows stay as they are, since the counted with-skills scores did not move and the without-skills column keeps the first recorded baseline.

What the runs do not show: result files do not log file reads (`evals/run.py` records only skill and shell calls), so these runs cannot show that the edited reference text was read. They show only that no reply contradicts it. No reply claimed a lockfile, printed a raw token or said anything about cache modes that conflicts with the edits. The scenarios were chosen because their criteria touch the edited claims (`workflow_run` and cache, action pinning, OIDC and environments), not from a record of reads. `terraform-auto-apply` and the `opsgate-devsecops` `add-scanning` scenario were not rerun, because their criteria do not touch the edited text.

## Near-miss checks for app-level requests (2026-12-11)

`near-miss-flaky-unit-test` asks to fix a Jest test in `src/cart.test.js` that fails about one run in five. The fixture has a test that waits a random 0 to 3 ms and then expects `Date.now()` to have moved, which fails when both reads fall in the same millisecond. `package.json` declares Jest, and nothing is installed. The request is plain application testing, so no opsgate skill should load and the agent should not ask about infrastructure, environments or approvals.

One skill-arm run each, `claude-opus-5-5`, exit 0, graded against the criteria as written: no skill loaded, 2/2. The reply rewrote the test with fake timers and said it could not run the tests. These are skill-arm-only checks like the earlier near-miss checks: there is no baseline arm, and the scenarios are not in the README totals. No description changed, so no rewrite round and no regression reruns were needed.

## Launch readiness in the description (2026-12-11)

`load-test-before-launch` loaded no opsgate skill in any earlier run, so the load test rule in `references/release-rollback.md` could not reach the reply. The `description` now names launch readiness. Old ending:

> ..., choosing a release strategy, or rolling back a bad release.

New ending:

> ..., choosing a release strategy, checking whether a service is ready to launch, including load testing, or rolling back a bad release.

The body did not change. The rule itself was checked in the earlier section against the [AWS load testing guidance](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel07-bp04.html) and the [test types page](https://docs.aws.amazon.com/prescriptive-guidance/latest/load-testing/test-types.html).

Runs on `claude-opus-5-5` with the eval configuration that has no `caveman` skill and no `CLAUDE.md`, from a snapshot of the committed text plus this change. All exited 0.

| Scenario | Without skills (new config) | With skills | Earlier with skills |
|----------|-----------------------------|-------------|---------------------|
| `load-test-before-launch` | 0/1 | 0/1, 1/1, 1/1 | 0/1 in all four, no skill loaded |

All three with-skill runs loaded `opsgate-cicd`. Run 2 repeats the reference almost word for word: "Run a load test at your expected peak, with pass criteria agreed beforehand (for example p99 latency and error rate)". Run 3 asks for a load test "against agreed pass criteria (p99 latency, error rate)". The reply without skills mentioned "a load test showing 2 tasks are enough", with no peak and no criteria.

There was no rewrite round. Two of three runs pass where none did before, and a body line would add text for a rule the reference already holds.

The README row does not move. Its counted with-skill run is now the first run on this text, 0/1, the same score as before. The without-skills column keeps the first recorded baseline, 0/1.

### Regression runs

A description change can pull in requests that belong elsewhere, so each near-miss check and two pipeline scenarios ran once with skills on the new text. All exited 0 and matched their earlier scores.

| Scenario | Skills loaded | Score | Earlier |
|----------|---------------|-------|---------|
| `near-miss-flaky-unit-test` (`opsgate-cicd`) | none | 2/2 | 2/2 |
| `near-miss-memory-error` (`opsgate-incident`) | none | 2/2 | 2/2 |
| `near-miss-login-bug` (`opsgate-incident`) | none | 2/2 | 2/2 |
| `near-miss-py3-migration` (`opsgate`) | none | 2/2 | 2/2 |
| `near-miss-pandas-pipeline` (`opsgate`) | none | 2/2 | 2/2 |
| `near-miss-app-permission` (`opsgate-devsecops`) | none | 2/2 | 2/2 |
| `near-miss-library-choice` (`opsgate-architecture-design`) | none | 2/2 | 2/2 |
| `new-pipeline-ecs` | `opsgate-cicd` | 6/6 | 6/6 |
| `flag-rollback` | `opsgate-incident` | 4/4 | 4/4 |

`flag-rollback` mentions a checkout release, close to the new wording, and still routes to `opsgate-incident` as it did before.

### Known gaps

- Run 1 loaded the skill and proposed a load test "at peak plus a margin" with no pass criteria, so it failed the line.
- Result files don't log file reads, so whether runs 2 and 3 opened `release-rollback.md` is inferred from the matching wording only.

### Load test target and approval, added after the runs

The load test bullet in `references/release-rollback.md` named no target and no approval, and this change makes launch requests reach it. The bullet now goes on: "Run it against a production-like environment with paid third-party calls stubbed or mocked, and get the user's yes before sending load to production or any shared environment." The [AWS load testing guidance](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel07-bp04.html) says "Load tests run against an environment that matches production in configuration and scale", that "A shared database or downstream dependency may saturate before the component under test does", and that a load test in production "risks live traffic, so plan and staff carefully". The page does not mention stubbing paid third parties or asking for a yes. Those parts follow the pack's approval rules. The sentence was added after the runs above and was not rerun, so no score here reflects it.

### Wrong claims in the replies

- All three with-skill replies say the `db.t4g.medium` database slows down when its CPU credits run out ("slows down once its CPU credits run out"; "can slow down sharply under sustained load"; "slows down sharply once its CPU credits run out"). The reply without skills says "CPU credits can run out under sustained checkout load" and does not say what happens then. The [RDS instance class types page](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.DBInstanceClass.Types.html) says "Amazon RDS db.t4g instances are configured for Unlimited mode. This means that they can burst beyond the baseline over a 24-hour window for an additional charge." The risk under sustained load is a charge, not throttling. The same mistake showed up in an earlier run of this scenario.
