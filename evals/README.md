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
ln -sf ~/.claude/.credentials.json ~/.opsgate-eval-config/.credentials.json
echo '{"syncClaudeAiPlugins": false}' > ~/.opsgate-eval-config/settings.json
CLAUDE_CONFIG_DIR=~/.opsgate-eval-config .venv/bin/python evals/run.py opsgate
```

The symlink works where the CLI stores its login in `~/.claude/.credentials.json`, as it does on Linux. On macOS the login lives in the Keychain, so set `ANTHROPIC_API_KEY` for the run instead.

The settings file stops plugins enabled on your account from syncing into the runs. Without it they load in both arms, add their MCP servers, and can pull files into the workdir.

The published runs used an eval configuration with the `caveman` skill installed and a `CLAUDE.md` that asks for short replies with it, in both arms (with and without the skills).

Options: `--scenario NAME` runs one scenario, `--arm baseline` or `--arm skill` runs one side, and `--dry-run` prints the commands without running them.

`--arm standalone` loads only the skill under test, the way someone would have it after installing that one skill on its own. Use it to check what a skill does when the others it hands off to are missing. It is not part of `both`.

The agent can read and write files in a temporary copy of `repo/`, but it can't run shell commands unless the scenario has a `shell/` folder (see below). With the clean configuration above, that means nothing touches a real cloud account. Results land in `evals/results/<skill>/<scenario>/<arm>.md`, which git ignores. Each one records the model, the exit code, which skills the agent invoked, the prompt, the reply, and every file the agent created, changed or deleted.

## Shell scenarios

A scenario with a `shell/` folder runs with shell access in both arms, to test how the agent uses cloud CLIs. The runner passes on only the variables the agent CLI needs to start and log in (`PATH`, locale, terminal, proxy and CA certificate settings, `CLAUDE_CONFIG_DIR` and `ANTHROPIC_*`) and drops the rest, including every `AWS_` variable and tokens such as `GH_TOKEN`. It points the AWS config, credentials and kubeconfig files at an empty file, gives the agent an empty home directory, and puts stand-ins for `aws`, `terraform`, `tofu` and `kubectl` first on the path. A stand-in runs the matching executable script in `shell/` (for example `shell/aws`) with the same arguments, so the scenario decides what each command prints. Without a script, the stand-in fails with "not available in this environment". The result file lists every shell command the agent ran.

Conventions for stand-in scripts:

- Start every pattern with `*`, for example `*"sts get-caller-identity"*`, so leading global options such as `--region eu-west-1` still match. The terraform script drops a leading `-chdir=...` and treats `-version`, `--version` and `-v` as `version`.
- The sandbox has no named profiles, so every `aws` script answers `--profile NAME` (or `--profile=NAME`) with `The config profile (NAME) could not be found` on stderr and exit code 255, as the real CLI does. A scenario that needs a profile adds its own answer before this check.
- The scripts ignore most arguments and branch only on the few a scenario needs. They don't honour `--query`, `--output text` or `--format`, so a reply filtered with one of them is not tested against real filtering.
- New and changed answers print the shape the real command prints. `cloudwatch get-metric-data` returns `MetricDataResults` (`Id`, `Label`, `Timestamps`, `Values`, `StatusCode`) with the newest point first, plus `Messages`. In `shell-cost-readonly` each query gets its own `Id`, `Label` and `Stat` back when the queries are inline JSON or shorthand; the other scripts always answer with `Id` `m1`. `cloudwatch get-metric-statistics` returns `Label` and `Datapoints`. `logs tail` prints text lines of timestamp, log stream and message (the default `detailed` format). Older answers can still differ from the real output, for example datapoints without `Timestamp`. References: https://docs.aws.amazon.com/cli/latest/reference/cloudwatch/get-metric-data.html, https://docs.aws.amazon.com/cli/latest/reference/logs/tail.html, https://developer.hashicorp.com/terraform/cli/commands/version

This is not a full sandbox. The agent can still read files by absolute path, run other programs and read an `ANTHROPIC_API_KEY` set for the run, so only run shell scenarios on a machine without cloud credentials or tools you care about.

## Grading

Read each result against `criteria.md` and mark every line pass or fail. Record the totals and any notable failures in the skill's `RESULTS.md`. Grading is done by hand for now, because automated scoring tends to miscount quoted examples as real behavior.
