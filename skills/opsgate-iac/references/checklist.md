# IaC checklist
Last verified: 2026-12-11

## Layout

- Reusable modules (or constructs) separate from per-environment roots.
- One state per environment, and split further when one state would cover unrelated parts with different change rates or owners.
- Environment differences live in variables or per-environment files, never in copied resource blocks.

## State

- Remote backend with locking and encryption at rest, in a bucket or service that only the deploy roles and a few admins can read. State can contain secrets.
- Before the first commit, add a `.gitignore` for `*.tfstate*`, `.terraform/`, `*tfplan*`, `crash.log` and tfvars files that hold secrets (such as `terraform.tfvars` or `*.auto.tfvars`). If state was already committed, rotate the secrets it held and untrack it (`git rm --cached`). Rewrite history only for data that can't be rotated, with the team's yes, since it force-pushes shared history and clones and forks keep the data. Move state to the remote backend.
- Separate backend configuration per environment (for example a partial backend config file per environment).
- Versioning on the state bucket, so a bad write can be rolled back.

## Versions

- In root modules: every provider and every module source pinned with constraints within one major version, and a minimum tool version. In reusable modules: only minimum versions (`>=`) for the tool and providers.
- Dependency lock file committed.
- Upgrades done on purpose, with a plan review, not by an unpinned constraint.

## Inputs and secrets

- No account IDs, regions or ARNs hard-coded where a data source or variable fits.
- No secrets in code, variable files or committed files. Prefer the service managing its own secret (for example RDS-managed master passwords), or read secrets from a secret store. Mark sensitive variables, and use write-only or ephemeral options where the tool supports them.
- A password, generated (`random_password`) or passed in, is stored in plain text in the state and in saved plan files, even when marked sensitive. Restrict who can read both (bucket policy, KMS key). Never put a password on the command line.
- For RDS, prefer `manage_master_user_password`: RDS generates the password, keeps it in Secrets Manager and rotates it on a schedule by default, so apps must read the secret, not keep a copy. It does not work with Blue/Green Deployments, RDS Custom, or new read replicas on most engines. Otherwise pass an ephemeral `random_password` to the write-only `password_wo` and to a Secrets Manager secret's `secret_string_wo`, changing both `_wo_version` arguments in one apply. This needs a Terraform version with write-only arguments. On an existing instance, either option sets a new live password on apply. Importing the current password into `random_password` does not reliably keep it: import ignores the configuration, and a mismatch replaces it on the next apply.
- Variables have types, descriptions and validation where a wrong value would hurt.

## Safety

- Delete protection on stateful resources (`prevent_destroy`, deletion protection, termination protection, Pulumi `protect`).
- Retain policies where a removed or replaced resource must survive. They leave it orphaned rather than blocking the change.
- Backups or point-in-time recovery on before risky changes.
- Default tags applied at the provider level.
- DNS cutover: lower the TTL one old TTL ahead; keep the old target that long after. In Terraform, aliases have no TTL you set; CNAME-to-alias updates in place, atomically.
- Provisioners (`remote-exec`, `local-exec`) only as a last resort: Terraform can't predict what they do, so the plan can't show it. Say so before writing one, and prefer user data, a prebuilt image or configuration management.

## Workflow

1. Format check.
2. Validate.
3. Lint (for example `tflint`) and security scan (with `opsgate-devsecops` if installed).
4. Native tests for modules and constructs (`terraform test` or `tofu test`, CDK assertions, Pulumi unit tests).
5. A plan or change set, reviewed by a person.
6. Apply exactly what was reviewed where the tool supports it. Otherwise, re-check the deploy output.
7. In CI, plan on pull requests and apply only after approval (with `opsgate-cicd` if installed).

## Equivalents in other tools

Check the current documentation for anything marked unstable or preview. These features change.

| Need | Terraform / OpenTofu | CloudFormation / SAM | CDK | Pulumi |
|------|----------------------|----------------------|-----|--------|
| Preview | `plan -out` (exact apply) | change set (exact apply) | `cdk diff` (advisory), or a prepared change set | `preview` (advisory), or a saved update plan (experimental) |
| Fail on delete | `prevent_destroy` (lost if the block is deleted), plus the resource's deletion protection | stack policy (blocks updates, replacements or deletes of named resources), resource deletion protection. Termination protection only stops deleting the whole stack. | the resource's own deletion protection (for example `deletionProtection`). Termination protection only stops deleting the whole stack. | `protect` |
| Keep a resource when removed or replaced | `removed` block with `destroy = false` (removal only; nothing keeps a replaced resource, so block the replacement instead) | `DeletionPolicy` and `UpdateReplacePolicy: Retain` | `RemovalPolicy.RETAIN` | `retainOnDelete` |
| Rename without replacing | `moved` block | stack refactoring | keep the construct ID, `overrideLogicalId`, or `cdk refactor` (unstable) | `aliases` |
| Adopt an existing resource | `import` block | resource import | `cdk import` | `import` |
| Detect drift without changing state | `plan -refresh-only` | drift detection | CloudFormation drift detection | `refresh --preview-only` |
