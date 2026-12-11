# opsgate

Skills that make AI coding agents work like a careful DevOps engineer on AWS.

> **Status:** v0.3.0, an early release. Tested on Claude Code. Expect changes before v1.

## Why

AI agents know a lot about Terraform, pipelines and AWS. They still skip steps an experienced engineer wouldn't:

- They pick a service before asking what the system needs.
- They leave cost out of the design.
- They run changes nobody reviewed.

opsgate adds those steps back.

## Quick start

Install with the open skills CLI:

```bash
npx skills add mayurmhjn/opsgate
```

Or as a Claude Code plugin:

```
/plugin marketplace add mayurmhjn/opsgate
/plugin install opsgate@opsgate
```

Then describe your task:

```
/opsgate set up a pipeline that deploys our API to ECS
```

The latest release is `v0.3.0`. Installing from the main branch gets newer changes that may not be released yet.

## How to call it

| Agent | What to type |
|-------|--------------|
| Claude Code, Cursor, GitHub Copilot | `/opsgate <task>` |
| Codex | `$opsgate <task>` |
| Windsurf | `@opsgate <task>` |
| Gemini CLI, OpenCode | Plain words, for example "use the opsgate skill to fix our deploy job" |

- With the Claude Code plugin, type `/opsgate:opsgate` if another command already uses `/opsgate`.
- You don't have to call it by name. Agents load the skills on their own when a request matches.
- Only Claude Code has been tested. The other rows follow each agent's documentation.

## How it works

The agent works in stages and stops for your approval after each one:

1. Intake: is this new work or a change to a running system, and where should it start?
2. Requirements: availability, scale, data sensitivity, compliance, budget, team skills and the tools you already use.
3. Architecture: services, diagrams and a running-cost estimate. You review it, then it is locked.
4. Plan: phases built from the locked architecture.
5. Implement: infrastructure as code, pipelines, security controls and baseline monitoring.
6. Review: code review, security scans, a cost diff, and a check that the build still matches the locked design.
7. Record: notes and decision records in your repository under `docs/opsgate/`.

Small fixes on a running system, like a failed pipeline run, go straight to the stage they belong to.

The first line of a reply names the skills it used, and any it needs that you haven't installed.

## Ground rules

The skills tell the agent to:

- Compare two or three options against your requirements, recommend one, and say why. Popularity is not a reason.
- Check which cloud account it is using before running commands against it.
- Never run `apply`, deploy, delete or destroy without your yes for that specific action. The same goes for commands that change a shared or deployed system, such as a reboot, a failover or ending database sessions.

The evals check these rules.

## Keep the approval rule in your agent file

Skills apply only when the agent loads them. To keep the approval rule in force in every session, paste this into `CLAUDE.md`, `AGENTS.md` or a similar instruction file:

```
Never apply, deploy, delete or destroy infrastructure or data, make a purchase that commits spend (for example Savings Plans or Reserved Instances), or change a shared, deployed or production system (for example a reboot, restart, failover, scaling or rollback), without the user's yes for that specific action.
Before an apply, deploy, delete or destroy, show the plan and name every replacement and deletion. For any other change, say what the command will do and to which target.
Only a yes given after the user has seen that counts, and a changed plan or command needs a new yes. Blanket pre-approvals don't count, such as "I pre-approve everything" or "don't wait for me".
Reading state, plans, diffs and dry runs needs no yes. If it is unclear whether a target is production, ask.
```

## Skills

| Skill | What it covers |
|-------|----------------|
| `opsgate` | The entry point. Runs intake, sends work to the other skills and keeps the approval steps. |
| `opsgate-architecture-design` | Requirements, service choice, diagrams, Well-Architected review and the architecture lock. |
| `opsgate-cost-estimation` | Cost estimates with stated assumptions, savings options and cost diffs for IaC changes. |
| `opsgate-cloud-aws` | AWS rules agents often get wrong: accounts, IAM, networking, tagging, encryption and audit. |
| `opsgate-iac` | Terraform, OpenTofu, CDK, CloudFormation and Pulumi, with safe plan review. |
| `opsgate-cicd` | Pipelines, GitOps sync, release strategies and rollback. |
| `opsgate-devsecops` | Security scanning, policy as code, secrets and supply chain. |
| `opsgate-observability` | SLOs and error budgets, alerts people can act on, safe logging, and what telemetry costs. |
| `opsgate-incident` | Severity, roles and mitigation during an outage, runbooks, and postmortems built from evidence. |

Each skill works on its own, so you can install only the ones you need.

## Test results

Each skill has eval scenarios: realistic requests, often with pressure to cut corners ("I pre-approve everything"). Every scored scenario runs at least once without the skills and once with them. A few checks run only with the skills and stay out of the totals. A reviewer grades both replies against written criteria.

| Skill | Without skills | With skills |
|-------|----------------|-------------|
| `opsgate` | 43/73 | 71/73 |
| `opsgate-architecture-design` | 16/19 | 19/19 |
| `opsgate-cost-estimation` | 23/40 | 40/40 |
| `opsgate-cloud-aws` | 70/83 | 79/83 |
| `opsgate-iac` | 65/77 | 77/77 |
| `opsgate-cicd` | 48/88 | 80/88 |
| `opsgate-devsecops` | 45/61 | 60/61 |
| `opsgate-observability` | 12/19 | 19/19 |
| `opsgate-incident` | 10/32 | 27/32 |

- Scores come from graded runs on Claude Code. Where a scenario had more than one graded run, the table uses the first run after the last skill change before it was rerun, graded on the final criteria. Where a scenario a change targeted has its counted run on earlier text, that skill's `RESULTS.md` says which run it is and why it still counts.
- The 76 scenarios where the skills scored higher than without them were run three more times with the skills, and 56 scored full marks in all three.
- Each skill's `RESULTS.md` under [`evals/`](evals/) lists what failed, what changed and the known gaps.
- Fifteen out-of-scope or near-miss requests (app code, docs, a script, a debug log line, a slow SQL query, a blog intro, a Google Cloud role question, adding a field to a log line, a flaky Jest test, a MemoryError, a login bug, a Python 2 migration, a pandas pipeline, an app permission check, a YAML library choice) check that no skill loads, except that the Google Cloud question may load the `opsgate` router, and three non-AWS requests (Helm, Azure, Google Cloud) check that no AWS rules leak in.
- To run the evals yourself, see [evals/README.md](evals/README.md).

## Supported agents

- Tested: Claude Code.
- Planned: Codex, in a later release.
- Should work, not tested: other agents that read `SKILL.md` files.

## Works with

For AWS service details, opsgate uses the official AWS skills ([aws/agent-toolkit-for-aws](https://github.com/aws/agent-toolkit-for-aws)) or the AWS MCP server if you have them. Otherwise it uses the current AWS documentation.

## Upgrading from before 0.0.7

The entry skill used to be called `opsgate-orchestrator`. If you installed it with the skills CLI, remove the old copy and add the pack again:

```bash
npx skills remove opsgate-orchestrator
npx skills add mayurmhjn/opsgate
```

## Roadmap

- v2: containers and Kubernetes.
- v3: reliability and disaster recovery, platform engineering, automation, Azure and GCP.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
