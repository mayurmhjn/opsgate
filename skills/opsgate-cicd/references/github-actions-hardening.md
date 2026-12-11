# GitHub Actions hardening
Last verified: 2026-12-11

For GitLab CI, Jenkins and AWS CodePipeline, see `other-ci.md`.

## Triggers

- `pull_request_target`, `workflow_run` and `issue_comment` run in the default-branch context, with access to secrets and a token that can write. Never check out and run pull request code in them. Run untrusted code in `pull_request`, and pass results to a privileged follow-up workflow as artifacts.
- Artifacts produced by untrusted runs are untrusted data. In the privileged workflow:
  - never execute them, or run package managers or `npx` with the working directory inside them (they can carry `node_modules/.bin`, `.npmrc` or scripts)
  - never write their contents to `GITHUB_ENV`, `GITHUB_OUTPUT` or into `${{ }}` expressions without validating them
  - extract them to a separate directory, check the contents, and run only tools installed outside the artifact, from a working directory outside it (never `working-directory` set to the artifact folder)
- Cache poisoning: a cache saved in the default branch's scope is restored by every later privileged run, and restore keys match by prefix. `pull_request_target`, `issue_comment` and `workflow_run` get read-only access to those caches unless the workflow sets a write-capable `cache-mode`, so never set one there. Keep untrusted code out of default-branch workflows, and consider `cache-mode: none` in release and deploy builds.

## Untrusted input

- Never put `${{ github.event.* }}` fields such as titles, bodies, branch names or commit messages, or `inputs.*`, directly inside a `run` script. Pass them through `env:` and quote them as shell variables.

## Permissions and credentials

- Set the top-level `permissions` to the minimum (often `contents: read`), and grant more per job only where needed. The repository or organization setting only sets the default. A `permissions` key in the workflow can still raise it, except where fork pull requests get a read-only token.
- Use `persist-credentials: false` on checkout unless a later step needs to push, so later steps can't reuse the stored token. Older checkout pins write it to `.git/config`.
- Prefer the built-in token or a GitHub App token over personal access tokens.
- Use OIDC to the cloud provider. Roles that deploy or apply to production trust only the protected environment's subject (`environment:NAME`), not a branch subject, because default-branch triggers such as `workflow_run` share the branch ref. The environment subject names no branch, so any branch whose job targets that environment can assume the role. Limit the environment's deployment branches to the ones allowed to deploy, and don't call the change stricter until that rule is in place. Customize the subject claim where a branch subject must stay. Environments and deployment branches in private or internal repositories need GitHub Pro, Team or Enterprise. On GitHub Free, a private repository can't configure an environment, so trust a customized subject that includes `repo`, `ref` and `event_name` and trust only the expected event, for example `event_name:push`, with an exact match, so a `workflow_run` on the default branch can't use the role. Customizing changes the `sub` format for every workflow in the repository, so update the other roles' trust policies at the same time. Repositories that use the immutable subject format (new ones, and older ones that opted in) put owner and repository IDs in the subject (`repo:ORG@ID/REPO@ID:...`), also when claims are customized, so read the subject from a real token (for example by printing the decoded claims in a test job, never the raw token) before writing the trust policy.
- Production deploy jobs use a protected environment with required reviewers. The reviewers are the control. A branch rule alone doesn't stop default-branch triggers. Create that environment, with reviewers and deployment branches, before merging a workflow that names it or creating the role that trusts it. A job that names a missing environment creates it with no protection and runs at once with the `environment:` subject. Keep the deploy role ARN only in that environment's variables, with no repository- or organization-level copy, so such a job gets no role.
- On GitHub Free, Pro and Team plans, required reviewers and wait timers work only in public repositories. For a private or internal repository on those plans, say plainly that the environment gives no approval gate, and offer another one, such as a manual `workflow_dispatch` run limited to a trusted team.
- Secrets live in environments where possible, so only the gated job can read them.

## Self-hosted runners

- GitHub says self-hosted runners should almost never be used for public repositories. On a public repository, a fork's pull request runs its own copy of the workflow, so a job `if:`, label or branch filter can't keep it off the runner. Organization runner groups block public repositories by default; don't override that. On a private repository, anyone who can open a pull request from a fork can still reach the runner.
- When the goal is speed, offer larger GitHub-hosted runners and caching first. For tests that need a private network, run them from a private repository or on a push to `main` after review, and ask before giving CI network access to a shared database.
- Make each self-hosted runner ephemeral (`--ephemeral`) or just-in-time, on a fresh machine or container per job. These options only remove the runner after one job; files and processes on a reused machine stay unless something wipes or replaces it. Give the machine's role only what those jobs need.

## Supply chain

- Pin every third-party action to a full commit SHA, with its version in a comment (`uses: owner/action@<full sha> # vX.Y.Z`). Look up the current release and its SHA. Never write a remembered version or SHA.
- Where the repository has a workflow lockfile (`.github/workflows/actions.lock`, generated by `gh actions-lock` and never edited by hand), keep it current and onboard each workflow to it, instead of pinning that workflow's actions. Workflows not onboarded keep SHA pins, and reusable workflow calls need a full SHA, which the lockfile does not cover.
- Keep pins current with automated update PRs (Dependabot or Renovate).
- Deploy by image digest, or by an immutable tag in a registry that enforces tag immutability. Not every registry supports it.

## Reliability

- Key pull request and preview concurrency groups on the pull request number, not the branch name, because branch names from forks can collide.
- Concurrency groups per environment. Production deploys use `cancel-in-progress: false`, so a running deploy is never cancelled. By default only one run waits, and a newer pending run replaces an older one. Where every run must go out in order, add `queue: max` to the concurrency block (check the current docs for its limits).
- Timeouts on jobs, so a hung step doesn't block the queue.
- Cache dependencies with the setup action's built-in cache, keyed on the lock file, in workflows that only run trusted code.
