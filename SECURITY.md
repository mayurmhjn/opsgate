# Security policy

## Reporting a vulnerability

Please report security problems privately through [GitHub's private vulnerability reporting](https://github.com/mayurmhjn/opsgate/security/advisories/new). Do not open a public issue or pull request for them.

Include what you found, how to reproduce it, and which skill, script or file it affects. I will reply in the advisory thread and keep you updated until it is fixed.

## What counts

- A skill that tells an agent to skip an approval gate, run a destructive or production command without a yes, or handle secrets unsafely.
- A skill or reference that gives insecure advice, such as overly broad IAM permissions or disabled verification.
- A problem in the eval runner, the lint script or the CI workflow, for example a way to leak credentials or run untrusted code.

Wrong but harmless technical advice is a normal bug. Open an issue for that.

## Supported versions

Only the latest release gets fixes.
