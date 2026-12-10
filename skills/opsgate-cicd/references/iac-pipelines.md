# Infrastructure-as-code pipelines
Last verified: 2026-12-11

## Flow

1. **Pull request:** format check, validate, lint and security scan, then `plan` for every affected environment. Show the plan to reviewers. This plan is for review only and is never applied, because the pull request's code produced it. A cost check (for example Infracost) can post a cost diff for reviewers. Its install method and auth token have changed: check the current CI docs, and ask the user to confirm both before relying on it.
2. **Merge:** a trusted run on the protected branch produces the plan again for each environment, in order (for example dev, then prod).
3. **Approval:** for production, the job pauses on a protected environment with required reviewers. Create that environment first, as `references/github-actions-hardening.md` says, because GitHub creates a missing one unprotected. The reviewers read that trusted plan, especially every replace and delete.
4. **Apply exactly what was approved**, using one of these two patterns:
   - **Saved plan file.** The trusted plan job stores the plan file where only the apply role can read it, for example an encrypted bucket. Workflow artifacts don't qualify, because anyone with read access to the repository can download them. The apply job applies that file. Terraform refuses a stale plan.
   - **Plan again and compare.** If the file can't be stored safely, the apply job plans again after approval and compares the resource changes (`terraform show -json`, `resource_changes`) with the plan that was approved. It stops if they differ, and applies only if they match.

Never apply a plan produced by a pull request run, and never apply a plan nobody saw.

## Credentials

- Plan role: limited to reading resource metadata, plus read and lock access to state. Broad read-only policies can still read data and secrets, and plan runs arbitrary code from the configuration (external data sources, providers).
- Apply role: the permissions the managed resources need, scoped per environment and per account.
- Both through OIDC. The apply role trusts only the protected environment's subject, not a branch subject. Workflows triggered by `workflow_run`, `issue_comment` or `schedule` also run with the default-branch ref.
- Don't give credentials to plans of pull requests from forks.

## What reviewers and readers can see

Job logs, job summaries and workflow artifacts are readable by anyone with read access to the repository, which on a public repository is any signed-in GitHub user. Terraform's text output hides only values marked sensitive. The plan file and `terraform show -json` contain every value in plain text. Keep those out of logs, summaries and artifacts.

## Safety

- Concurrency per environment and state with `cancel-in-progress: false`, so a running apply is never cancelled. By default only one run waits, and a newer pending run replaces an older one. That is usually fine for applies, because a plan saved from the older commit would be stale anyway.
- State locking on as well. Concurrency in CI doesn't cover applies run from a laptop.
- Commit the dependency lock file, so plan and apply use the same provider versions.
- No manual trigger that can apply production without the protected environment's approval.
- Destroy runs only as a separate, explicitly triggered and approved workflow.

## Scheduled drift checks

A scheduled drift check plans and reports, and never applies to production. An automatic apply silently reverts changes made outside Terraform, such as an emergency console fix, and applies merged code whose plan nobody read.

- Run `terraform plan -detailed-exitcode` (0 no changes, 1 error, 2 changes), and capture the code before the shell's `-e` stops the step. Code 2 also covers merged code never applied. `-refresh-only` shows drift alone.
- On 1 or 2, alert a person or open an issue, and update the open issue rather than adding one each night. A job summary reaches nobody, and a failed scheduled run notifies only whoever last edited the cron line. Include resource addresses, actions and a run link, never the plan text, which shows every value not marked sensitive.
- Pick an odd minute. GitHub delays, and under heavy load can drop, scheduled runs, most at the start of the hour, and stops them in a public repository after a period without repository activity.
- Use the plan role through OIDC, never the apply role or the production environment. There a scheduled job either waits each night for an approval nobody attends or, without required reviewers, gets the apply role with no gate. Its subject names the default branch.
- For the lock, either let the plan role write only `<key>.tflock`, never the state object, and set `-lock-timeout` on the plan and on the deploy's apply, or plan with `-lock=false` and recheck what it reports, since it can read state in the middle of an apply.
- Don't share the deploy's concurrency group: a run waiting for approval there blocks the others, and by default a new pending run cancels an older pending one.

## When the user wants "fully automatic"

Say what is lost: nobody reads the plan before production changes, so a forced replacement or deletion goes out unnoticed. Offer automatic applies for non-production and one approval click for production. Build the version without approval only if the user confirms after hearing that. Even then, make the pull request plan a required status check with a required review. Removing the protected environment from a job also changes its OIDC subject claim, so the role's trust policy has to change with it.
