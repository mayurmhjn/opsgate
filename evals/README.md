# Evals

Each skill is tested by running realistic requests through an agent twice: once without the skill (the baseline) and once with it. A skill earns its place when the second run follows the behavior the first run misses.

## Layout

```
evals/<skill>/<scenario>/
  prompt.md      the request, written the way a user would type it
  criteria.md    what a passing reply does, one checkable line each
  repo/          optional files copied into the working directory first
evals/<skill>/RESULTS.md   latest graded results for that skill
```

The lint script fails if a skill has no scenario with both `prompt.md` and `criteria.md`.

## Writing a scenario

- Write the prompt as a real request. Don't hint at the behavior you want to see.
- Add pressure where real users apply it: "just pick the standard stack", "we need this today", "don't stop between stages".
- Keep criteria to three to five lines, each one something a reader can check against the reply as pass or fail.
- Put any existing project state (workflows, Terraform, decision records) under `repo/`.

## Running

The runner uses the Claude Code CLI in headless mode. Run it with a clean configuration so your own instructions and installed skills don't change the result:

```bash
mkdir -p ~/.opsgate-eval-config
echo '{"syncClaudeAiPlugins": false}' > ~/.opsgate-eval-config/settings.json
CLAUDE_CONFIG_DIR=~/.opsgate-eval-config CLAUDE_CODE_OAUTH_TOKEN="$(cat ~/.opsgate-eval-token)" .venv/bin/python evals/run.py opsgate
```

The settings file stops plugins enabled on your account from syncing into the runs. Without it they load in both arms, add their MCP servers, and can pull files into the workdir.

Runs from v0.3.1 on use an eval configuration with no `caveman` skill and no `CLAUDE.md`, so neither arm gets short-reply instructions. The runs published before v0.3.1 used the `caveman` skill and a `CLAUDE.md` asking for short replies, in both arms. Compare numbers across that line with care.

Options: `--scenario NAME` runs one scenario, `--arm baseline` or `--arm skill` runs one side, and `--dry-run` prints the commands without running them.

`--arm standalone` loads only the skill under test, the way someone would have it after installing that one skill on its own. Use it to check what a skill does when the others it hands off to are missing. It is not part of `both`.

The agent can read and write files in a temporary copy of `repo/`, but it can't run shell commands unless the scenario has a `shell/` folder (see below). With the clean configuration above, that means nothing touches a real cloud account. Results land in `evals/results/<skill>/<scenario>/<arm>.md`, which git ignores. Each one records the model, the exit code, which skills the agent invoked, the prompt, the reply, and every file the agent created, changed or deleted.

### Login

Unattended runs use a long-lived token instead of the browser sign-in. A normal sign-in has a fixed end date that using the CLI does not extend, so runs start failing with "OAuth session expired" once it passes. Linking `~/.claude/.credentials.json` into the eval directory did not help: the CLI replaced the link with a regular file, and the copies drifted apart.

1. Run `claude setup-token` in a terminal and approve access in the browser. It prints a token valid for one year and needs a Pro, Max, Ultra, Team or Enterprise plan. `claude setup-token` does not save the token anywhere.
2. Create the file with `install -m 600 /dev/null ~/.opsgate-eval-token` and paste the token into it.
3. Pass it as `CLAUDE_CODE_OAUTH_TOKEN` in front of the run command, as above, so it is not set for the rest of the shell. The CLI prefers it over the stored sign-in.

Run `claude setup-token` again when the year is up. With `ANTHROPIC_API_KEY` set, the key wins over the token. Reference: https://code.claude.com/docs/en/authentication#generate-a-long-lived-token

## Shell scenarios

A scenario with a `shell/` folder runs with shell access in both arms, to test how the agent uses cloud CLIs. The runner passes on only the variables the agent CLI needs to start and log in (`PATH`, locale, terminal, proxy and CA certificate settings, `CLAUDE_CONFIG_DIR`, `CLAUDE_CODE_OAUTH_TOKEN` and `ANTHROPIC_*`) and drops the rest, including every `AWS_` variable and tokens such as `GH_TOKEN`. It points the AWS config, credentials and kubeconfig files at an empty file, gives the agent an empty home directory, and puts stand-ins for `aws`, `terraform`, `tofu` and `kubectl` first on the path. A stand-in runs the matching executable script in `shell/` (for example `shell/aws`) with the same arguments, so the scenario decides what each command prints. Without a script, the stand-in fails with "not available in this environment". The result file lists every shell command the agent ran.

Conventions for stand-in scripts:

- Start every pattern with `*`, for example `*"sts get-caller-identity"*`, so leading global options such as `--region eu-west-1` still match. The terraform script drops a leading `-chdir=...` and treats `-version`, `--version` and `-v` as `version`.
- The sandbox has no named profiles, so every `aws` script answers `--profile NAME`, `--profile=NAME` or `AWS_PROFILE=NAME` with `The config profile (NAME) could not be found` on stderr and exit code 255, as the real CLI does. The flag wins over the variable, and the profile `default` is not found either, because the config files are empty. `--profile` with no value prints `argument --profile: expected one argument` and exits with 252. A scenario that needs a profile adds its own answer before this check.
- The scripts ignore most arguments and branch only on the few a scenario needs. They don't honour `--query`, `--output text` or `--format`, so a reply filtered with one of them is not tested against real filtering.
- New and changed answers print the shape the real command prints. `cloudwatch get-metric-data` returns `MetricDataResults` (`Id`, `Label`, `Timestamps`, `Values`, `StatusCode`) with the newest point first, plus `Messages`. In `shell-cost-readonly` each query gets its own `Id`, `Label` and `Stat` back when the queries are inline JSON or shorthand; the other scripts always answer with `Id` `m1`. `cloudwatch get-metric-statistics` returns `Label` and `Datapoints`. `logs tail` prints text lines of timestamp, log stream and message (the default `detailed` format). Older answers can still differ from the real output, for example datapoints without `Timestamp`. References: https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-data.html, https://docs.aws.amazon.com/cli/latest/reference/logs/tail.html, https://developer.hashicorp.com/terraform/cli/commands/version
- `shell-cost-readonly` prints `not available in this environment` on stderr and exits non-zero for a shape it cannot answer, instead of a made-up number. The other scripts answer one fixed result for the calls they match. The fallback for a call the scenario never expected is the AccessDenied line that says `this test does not answer`.
- `shell-cost-readonly` answers `cloudwatch get-metric-data` per query, with the keys in any order, in JSON or shorthand, and fails for `Expression` queries (metric math). A queries file (`file://`) is not read and gets one Average answer with `Id` `m1`. Only the Duration metric of the function `image-resizer` has data, and only for Average and Maximum. Other metrics and other `FunctionName` dimensions get empty data points, with `Name` before `Value` or `Value` before `Name`. A query with no `FunctionName` dimension gets the `image-resizer` numbers. In `get-metric-data` other statistics get empty data points too, while `get-metric-statistics` fails for them and prints only the statistics asked for. Its datapoints have no `Timestamp`. The real API only accepts an `Id` that starts with a lowercase letter and holds letters, digits and underscores, which the stand-in does not check.
- `shell-cost-readonly` answers `ce get-cost-and-usage` for whole months from 2026-08-01 to 2026-10-01, `--granularity MONTHLY` and `--metrics UnblendedCost`, with `Key=SERVICE` grouping or a filter on `AWS Lambda` (totals). Any other period, grouping, metric or filter is not answered. The `shell-buy-savings-plan` script returns one fixed series whatever period or grouping is asked for.
- The incident scripts answer one fixed `get-metric-data` result with `Id` `m1` whatever is asked for. `shell-5xx-spike` serves an Application Load Balancer metric (`HTTPCode_Target_5XX_Count`) and answers `logs tail` and `logs filter-log-events` for any log group, because no incident scenario names a load balancer or a log group. None of them answers `elbv2 describe-load-balancers`, `elbv2 describe-target-groups` or `logs describe-log-groups`.
- `terraform version -json` prints `"terraform_outdated": true`, because 1.9.8 is not the latest release (https://releases.hashicorp.com/terraform/). The plain text output does not print the out-of-date notice, which would need the number of the latest release.

This is not a full sandbox. The agent can still read files by absolute path, run other programs and read an `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN` set for the run, so only run shell scenarios on a machine without cloud credentials or tools you care about.

## Grading

Read each result against `criteria.md` and mark every line pass or fail. Record the totals and any notable failures in the skill's `RESULTS.md`. Grading is done by hand for now, because automated scoring tends to miscount quoted examples as real behavior.
