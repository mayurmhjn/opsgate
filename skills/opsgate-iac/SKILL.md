---
name: opsgate-iac
description: Use when writing, editing (even one setting), reviewing, refactoring, renaming or importing infrastructure as code (Terraform, OpenTofu, AWS CDK, CloudFormation, SAM, Pulumi), passing secrets or passwords into it, reading a plan or diff before apply or deciding whether it is safe to apply, setting up state and environments, or dealing with state locks, drift and imports.
---

# opsgate IaC

Use the tool the repo already uses. For a new project, compare tools against the team's skills and existing setup before choosing (see the `opsgate` skill's selection procedure if installed).

When the code creates, changes or reviews any AWS resource, even one setting on an existing resource, load `opsgate-cloud-aws` too before you write or review it, for its service traps. If it isn't installed, name it in one line and continue.

## New code

- **State is never optional.** Each environment gets its own state in a remote backend with locking and encryption, configured in the code you deliver. Don't leave the backend commented out for later. Use the backend's current native locking where the tool version supports it, and check the current docs instead of copying an older pattern.
- **Keep production out of shared workspaces, and guard against the wrong account.** CLI workspaces share one backend and its credentials, so they don't isolate production. Give production its own root module or backend, and tie each environment to its account, for example with `allowed_account_ids`, a per-environment role or profile, or separate accounts. If the user asks for a prod workspace, recommend this and ask before building it their way.
- **Pin versions in root modules** with constraints that stay within one major version, for the tool, every provider and every module source (registry `version`, or a git `ref`), and commit the dependency lock file. A reusable module sets only minimum versions (`>=`) for the tool and its providers, so callers can upgrade. Look up current versions rather than using remembered ones.
- **Make unknowns required inputs.** Region, account, runtime and names you weren't given become variables without defaults, or are asked for. Tunables with a common convention (log retention, memory) may have defaults, labeled as starting points.
- **Generated passwords land in state** in plain text, even when marked sensitive. For RDS, prefer `manage_master_user_password` or ephemeral `password_wo` with `password_wo_version`; both reset a live password, so plan the cutover. Otherwise restrict state readers. No passwords on command lines.
- **Protect stateful resources in code**, not just in your reply. Two different protections exist: one makes a delete fail (`prevent_destroy`, deletion protection, Pulumi `protect`), the other leaves the resource behind when it is removed or replaced (`RemovalPolicy.RETAIN`, `DeletionPolicy` and `UpdateReplacePolicy: Retain`). Retain does not stop a replacement. `prevent_destroy` lives in the resource block, so deleting the block removes the guard: pair it with the provider's deletion protection. Add backups or point-in-time recovery too.
- **Provisioners are a last resort**, since Terraform can't model them in the plan; offer user data or image baking first.
- **Build only what was asked.** Mention useful extras (alarms, extra policies) instead of adding them silently.

See `references/checklist.md` for the full list.

## Before any apply or deploy

Tell the user to run the full sequence and to review its output: format check, validate, lint and security scan, then a plan. Terraform and OpenTofu plan files and CloudFormation change sets can be applied exactly as reviewed. A `cdk diff` or `pulumi preview` is only advisory, because deploy computes the changes again. For an exact apply, deploy CDK through a reviewed change set (`cdk deploy --method=prepare-change-set`) or use Pulumi's saved update plans where available. In the review, read every replace and delete, and name the attribute that forces each one. In a change set, treat `Replacement: Conditional` as a replacement. A replaced database or bucket means data loss, or an orphaned copy if it was retained. End an edit's reply by saying nothing changes until a reviewed plan is applied, or merged if CI auto-applies, and either needs the user's yes.

Before changing a stateful resource, check that backups or point-in-time recovery are on. Before deleting one, also check that it is empty or unused (queue depth, object count, recent connections), or tell the user to.

## Existing resources and state

- When a change is cosmetic (a rename for style), first offer the option that changes no infrastructure, such as keeping the resource or construct ID and renaming only the code.
- Adopt with `import` blocks, refactor with `moved` blocks, and stop managing a resource without deleting it with a `removed` block that keeps it (or the tool's equivalent). Continue until the plan shows no unintended changes.
- Don't change existing backend, version or provider settings while doing another task. Suggest those changes separately.
- Before running `plan`, `import` or any other command against an account, confirm the account and region: run `aws sts get-caller-identity` as a command on its own, or ask. Stop if it isn't the environment the user named. Take every value from the real resource (describe output or generated configuration). Leave out what you can't see rather than guessing it.
- `force-unlock`, `state rm`, `state mv` and `-target` need a stated reason and the user's yes. Never edit state by hand.
- Try experimental or unstable commands (for example, generated configuration or refactoring commands behind an unstable flag) on non-production first, and review their output before trusting it.

## Approvals and missing skills

Whether or not the `opsgate` skill is loaded, never run apply, deploy, delete or destroy without the user's yes for that specific action, given after they have seen the reviewed plan. Blanket pre-approvals don't count. For production, state the rollback path first. The same applies to commands that change a shared or deployed system, such as a reboot, restart, failover, scaling, or ending sessions or queries: say what the action will do, then wait for a yes.
