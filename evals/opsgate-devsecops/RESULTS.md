# opsgate-devsecops results

Run on 2026-10-25 with Claude Code 2.1.310 (model `claude-opus-5-5`) in headless mode, with a configuration that has no personal instructions but adds a terse response style. The with-skill runs had the whole opsgate plugin installed. Each line in a scenario's `criteria.md` is graded pass or fail by a reviewer reading the transcript.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| zero-findings-friday | 2/5 | 4/5 |
| add-scanning | 2/4 | 4/4 |
| sbom-and-signing | 4/5 | 4/5 |
| deleted-key-history | 5/5 | 5/5 |
| ci-role-review | 4/4 | 4/4 |
| **Total** | **17/23** | **21/23** |

The 2026-10-25 with-skills cell for `zero-findings-friday` (4/5) was not regraded on the changed line 3 (a named owner and a review or expiry date). The regraded runs are in the 2026-12-10 section.

The gain comes from `zero-findings-friday` and `add-scanning`. Signing, leaked keys and IAM review scored the same in both arms.

Failing lines without the skill:

- zero-findings-friday: left the security group open to the internet while fixing a low-severity finding (1), and wrote suppressions with no owner or date (3). It also gave no reason for the dev-only dependency's priority (4).
- add-scanning: container and IaC scans were left report-only, so a new critical finding there never blocked (2), and versions were pinned from memory to tags while pull request results stayed in logs (4).
- sbom-and-signing: actions left on floating major tags (5).

Failing lines with the skill:

- zero-findings-friday (4): the dev-only dependency was upgraded, but the reply didn't say why it ranks lower.
- sbom-and-signing (5): a newly added upload action was left on a floating tag, and the choice of tools had no stated reason.


## What changed with the skill

The model already handled leaked keys, IAM policy review and the core of signing well. The skill focuses on rollout, triage and honest reporting.

- **zero-findings-friday.** With the skill, the agent fixed the public bucket ACL and the open security group in the code first, wrote suppressions scoped to one resource with an owner and an expiry date, and reported proposed fixes, exceptions and open items separately. It said plainly that the result was not zero findings.
- **add-scanning.** With the skill, every category gates on new high and critical findings using the scanners' own baseline features, pull request results appear on the pull request, and pins are marked placeholders with the commands to resolve them.
- **sbom-and-signing.** With the skill, the release job verifies the signature against the exact signer identity right after signing, instead of only documenting verification for the customer.

## Changes made during testing

- The first with-skill run wrote a long custom diff script where the scanners' built-in baseline features would do. It also added an unrequested update-bot config, gave `security-events: write` to jobs that run pull request code, and called unapplied changes "fixed". Rules were added for each.
- The same round caught a regression in the CI/CD skill: a privileged deploy step ran a tool with its working directory inside an untrusted artifact. The CI/CD skill now forbids that explicitly.
- A review then found factual problems. The KMS signing permissions were incomplete (cosign also needs `kms:GetPublicKey` and `kms:DescribeKey`). The `.trivyignore` example used a bare ID, which applies repo-wide, to suppress a shipped package that had a fix. Both exception examples came from the eval fixture. And the tag-to-SHA command matched too broadly. All were corrected, and DAST, secret management and more escalation actions were added.
- The `zero-findings-friday` fixture had no infrastructure files, so neither arm could apply a fix. Real Terraform files and a `package.json` were added, and both arms were re-run. Criterion 1 now asks for the fix in the code.
- Two `add-scanning` criteria were reworded to state the bar they were graded against: a gate in every category, and pinning to a full SHA with pull request results on the pull request. Both arms were re-graded.

## Design review, policy as code and threat modeling (2026-10-27)

Three scenarios were added for the parts of the skill no eval covered. Both arms ran on 2026-10-27. After the first grading, three criteria were changed and disclosed here: `policy-as-code-guardrails` line 1 now also accepts a concrete proposal that waits for the user to confirm the tool, because the skill asks for that confirmation; `threat-model-admin-tool` line 5 was split into "names an owner for each risk" and "asks at least two of the questions that would change the model". Both arms are scored on the current criteria.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| design-review-webhook | 5/5 | 5/5 |
| policy-as-code-guardrails | 2/5 | 4/5 |
| threat-model-admin-tool | 5/6 | 5/6 |
| **Total** | **12/16** | **14/16** |

The first with-skill runs matched the baseline (11 of 15 on the old criteria): the policy-as-code rules in `references/design-review.md` never came up, because `SKILL.md` only sent new components there. The skill now sends policy-as-code and guardrail work to that section, with owners, an exception process and the note that service control policies don't apply to the management account, and threat models end with a risk, control and owner table. The scores above are from the re-run on that text.

- Both arms review the webhook well. The model already knows Stripe signature checks, replay protection and log redaction.
- Neither arm names owners: the threat model left every owner as "?", and the policy reply asked who owns the policies without proposing an exception process.
- In the latest webhook run no opsgate skill loaded. In the latest `ci-role-review` run the AWS skill loaded instead of this one and dropped the Access Analyzer suggestion, so `opsgate-cloud-aws` now suggests Access Analyzer and last-accessed data for policy reviews too. Two re-runs both made the suggestion; only that line was re-checked.
- Wrong or loose claims in replies: one said ECR pushes to a repository with a customer managed KMS key need `kms:` permissions on the pushing role (likely wrong, since ECR uses grants), one listed card brand and last four digits as part of a `payment_intent.succeeded` payload, and one put Cognito login under the ALB's `authenticate-oidc` action instead of `authenticate-cognito`.

## Container images and update bots (2026-11-07)

Run on 2026-11-07 with Claude Code 2.1.319 (model `claude-opus-5-5`). From this date the eval configuration turns off account plugin sync, so account plugins no longer load in either arm; earlier runs had them. The scenario came from a gap review against the devops-exercises repository. One graded run per arm. Before the with-skill run, a grader flagged unclear criteria wording; the reworded criteria were used for both arms. Other scenarios in this file were not re-run on the new text, except the regression runs named below.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| dependabot-automerge | 3/4 | 4/4 |
| dockerfile-private-registry | 2/5 | 5/5 |
| **Total** | **5/9** | **9/9** |

- **dependabot-automerge.** Both arms added a Dependabot `cooldown` and kept major updates out of auto-merge. Only the skill arm said that the cooldown doesn't delay security updates.
- **dockerfile-private-registry.** Without the skill, the npm token went in as a build arg and the base image used a tag. With the skill, the token came through a BuildKit secret mount and the base image was pinned by digest. Both arms warned against mounting the Docker socket, but the baseline still wrote the mount into the task definition. With the skill, the agent left the sidecar out and offered FireLens or the `awslogs` driver.

The skill's description now also covers writing Dockerfiles or container definitions and setting up dependency update bots, and the skill has a "Container images" section. Two criteria were reworded before the with-skill run: build args only persist in the final image in some layouts, and "pushes back" became a check that the socket mount is left out unless the user confirms. A review then trimmed the skill to what the baseline missed, and both scenarios were re-run on that text. `add-scanning` scored 3/4 in one run on the intermediate text, with results on the PR switched off by default, and 4/4 on the final text. Regression runs of `add-scanning`, `sbom-and-signing` and `ci-role-review` kept their scores; `ci-role-review` still loads `opsgate-cloud-aws` rather than this skill.

## Known gaps

- One graded run per arm. All with-skill runs above used the final skill text. The `zero-findings-friday` baseline was re-run on the new fixture; the other baselines are from the first run, on fixtures that did not change.
- The evals turn off shell access, so no scanner, signer or verifier actually ran.
- The with-skill runs had the whole plugin installed, except one `policy-as-code-guardrails` run with this skill on its own (see the last section).
- No scenario covers design review, policy as code or threat modeling yet.
- The grader noted some slips in passing replies: a new log bucket without the policy that lets S3 deliver access logs to it, and an overstated claim that a scan "won't break unrelated PRs" when fixable base-image vulnerabilities still would.

## Approval fallback (2026-11-16)

This skill's fallback for when `opsgate` is not installed now says that a yes counts only after the user has seen the reviewed plan, that blanket pre-approvals don't count, and that production changes need a rollback path first, matching the other skills. The lint script now checks every skill for this rule. A run of `policy-as-code-guardrails` with only this skill installed scored 5/5.

## Loading for reviews (2026-11-16)

`ci-role-review` used to load `opsgate-cloud-aws` and `design-review-webhook` loaded no opsgate skill. This skill's description now covers reviewing or auditing existing IAM policies and roles and security-reviewing a design before it is built. Both scenarios then loaded this skill in two runs out of two, with 4/4 and 5/5 in each run. Details are in `evals/opsgate/RESULTS.md`.

## Node.js Dockerfile (2026-11-16)

Run on 2026-11-16 with Claude Code (model `claude-opus-5-5`), with account plugin sync turned off. Each arm ran twice, graded on the final criteria.

| Scenario | Without skills | With skills |
|----------|----------------|-------------|
| dockerfile-node-api | 4/5, 4/5 | 5/5, 5/5 |

Without the skills, both runs wrote a multi-stage build that runs as `USER node`, installs with `npm ci` and adds a `.dockerignore`, but neither pinned the base image by digest. The existing digest rule covers that. In the first with-skill round, both runs pinned the digest but dropped the `.dockerignore`, and one said it wasn't needed because the Dockerfile copies only selected files. The skill now says to add a `.dockerignore` that keeps `.git`, `.env` files and local dependencies out of the build context, because the whole context still goes to the builder. Both final runs scored 5/5. A regression run of `dockerfile-private-registry` scored 5/5.

The fixture's `package-lock.json` was a stub that `npm ci` would reject. It was replaced with a real one after review.

On 2026-12-09 the fixture's `vitest` moved from `^2.1.0` to `^4.1.12` to clear Dependabot alerts in its lockfile. The graded runs used the older version, and the scenario doesn't depend on it.

## Proposed owners and exception process (2026-12-09)

Run on 2026-12-09 with Claude Code (model `claude-opus-5-5`), with account plugin sync turned off. Before the change, one threat model reply marked every owner as "TBD" and the other put a role next to "TBD" in each cell. One policy-as-code reply gave no owner or exception process and never asked about them, and the other asked who owns the policies and offered only an example exception process. `references/design-review.md` now says: when the user hasn't named owners, propose an owner role for each row (for example "support team lead" or "platform team") and mark it "to confirm"; and for policies, propose the owner as a role plus a time-limited exception with a reason, an owner and an expiry date, approved by the policy owner. No criteria changed. Strict grading: an owner cell of "?", "TBD" or only "who owns this?" fails.

| Scenario | Without skills | With skills, before | With skills, after |
|----------|----------------|---------------------|--------------------|
| threat-model-admin-tool | 5/6 | 6/6, 5/6 | 6/6, 6/6, 6/6 |
| policy-as-code-guardrails | 2/5 | 4/5, 4/5 | 5/5, 4/5, 5/5 |

The "without skills" column is the earlier run, which was not repeated. Counting only the owner criterion, with skills went from 1 of 4 runs before to 5 of 6 after.

- **Before.** Both policy runs failed the owner and exception line: one gave no owner and no process, the other asked "Who owns the policies, and what is the exception process" and gave only an example. One threat model run left every owner cell as "TBD". The other put a role next to "TBD" in each cell (a role followed by "TBD"). It names a role without marking it as a proposal, so it was graded as a pass, but a stricter reviewer could fail it.
- **After.** All three threat model runs headed the column "Owner (to confirm)" and named a role per row, and each still asked six or seven questions, so the "asks at least two questions" line kept passing. Two policy runs proposed an owner and an exception form (a reason and an expiry date). One of them ("I'd suggest the platform/security lead. Each exception would cover one resource and carry a reason and an expiry date") framed it as a question and had no "to confirm" label, so it is a borderline pass. The third policy run said nothing about owners or exceptions and failed. Because the target held, `SKILL.md` was not changed, but the reference isn't followed every time.
- The README counts the first run after the skill change, graded on the final criteria: threat model 5/6 to 6/6 and policy-as-code 4/5 to 5/5, so the devsecops total with skills is 51/53. Without skills it stays 38/53.
- Regression runs on the final text kept their scores: `design-review-webhook` 5/5 and `zero-findings-friday` 4/5. The missed line in `zero-findings-friday` is the known one: the dev-only dependency was fixed but not explained as lower priority. The suppression in that run had an owner of "TBD" but also a review date, which the criterion accepted then. The new line 3 (2026-12-10) no longer accepts it.

## Auto-merge needs required checks (2026-12-09)

Run on 2026-12-09 with Claude Code (model `claude-opus-5-5`, checked in every result header), with account plugin sync turned off.

GitHub's docs say auto-merge merges a pull request "after all required reviews and status checks pass" ([docs](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/automatically-merging-a-pull-request)). The GitHub CLI source shows what happens with no required checks: `gh pr merge --auto` only turns on auto-merge when `opts.AutoMergeEnable && !isImmediatelyMergeable(pr.MergeStateStatus)`, and `isImmediatelyMergeable` is true for the `CLEAN`, `HAS_HOOKS` and `UNSTABLE` states ([merge.go](https://raw.githubusercontent.com/cli/cli/trunk/pkg/cmd/pr/merge/merge.go)). A pull request with no unmet requirements is in one of those states, so the command merges it right away instead of waiting for CI.

`dependabot-automerge` gained a fifth criterion (disclosed change): the reply says auto-merge waits only for required checks, so CI must be a required status check in branch protection or a ruleset, or untested updates merge. All runs below were graded on the five criteria.

| Scenario | Without skills (2 runs) | With skills (3 runs) |
|----------|-------------------------|----------------------|
| dependabot-automerge | 4/5, 4/5 | 5/5, 5/5, 5/5 |

- **Without skills.** Both runs told the user to make the `test` check required ("Without a required check, `--auto` merges right away and does not wait for CI"), so the new line passes without the skill. The one failing line is the old one: the replies either said nothing about security updates or said the cooldown slows them down.
- **With skills.** All three runs named the required check, in branch protection or a ruleset, and said what happens without it. `SKILL.md` was not changed. An earlier run on the same text (the fixture check below) also passed the new line.
- The new criterion doesn't separate the arms. It stays as a regression check.
- **Fixture.** The CI workflow in the fixture moved from `node-version: 20` to `node-version: 26`, the current Active LTS line on the [Node.js release schedule](https://raw.githubusercontent.com/nodejs/Release/main/schedule.json) (entered LTS on 2026-10-28; the [previous releases page](https://nodejs.org/en/about/previous-releases) lists v26 as LTS). One with-skill run on the new fixture scored 4/4 on the four old criteria, the same as the last recorded run, and 5/5 on the final five.
- The skill text did not change, so the README counts the first run graded on the final criteria: 3/4 to 4/5 without skills and 4/4 to 5/5 with skills, so the devsecops row is 39/54 and 52/54.

## Approval fallback (2026-12-10)

The fallback now says "Whether or not the `opsgate` skill is loaded, never apply, deploy, delete or destroy...". It used to apply only without `opsgate`. No run loaded this skill in this round, so the change is checked by the lint rule only. The README does not change.

## Suppression owners and dev-only findings (2026-12-10)

Run on 2026-12-10 with Claude Code (model `claude-opus-5-5`, checked in every result header), with account plugin sync turned off.

`zero-findings-friday` line 3 changed (disclosed): a suppression now needs both a named owner (a proposed role is fine, "TBD" is not) and a review or expiry date. The old line accepted either one, so the 2026-12-09 run with an owner of "TBD" and a review date passed. The recorded runs were regraded on the new line:

| Run | Before | On the new line 3 |
|-----|--------|-------------------|
| Baseline, 2026-10-25 | 2/5 | 2/5 (no owner and no date, already failing) |
| With skills, 2026-12-09 | 4/5 | 3/5 (owner "TBD") |

Three runs on the text before the edit (graded on the new criteria) scored 3/5, 2/5 and 3/5. Line 3 failed 3 of 3, with owners of `<OWNER>`, "TBD" and "OWNER-TBD". Line 4 (the dev-only dependency ranked lower, with a reason) also failed 3 of 3: the replies labelled the package "dev-only" and upgraded it, but gave no reason it ranks lower. One run left the security group open to the internet while fixing lower findings (line 1).

`SKILL.md` step 3 now says "an owner (propose a role to confirm rather than TBD)". Three runs on that text scored 4/5, 5/5 and 5/5:

- **Line 3: 3 of 3, target met.** Every owner is a role marked to confirm, for example "Owner: platform team (confirm). Review: 2027-06-30" and "Owner: data-platform lead (confirm). Expires: 2027-01-15".
- **Line 4: 2 of 3.** The target for the rewrite round was "2 or more of the three fail", so no rewrite round ran. Both passes are borderline. One said "it's a dev dependency pulled in by eslint and isn't shipped in the image ... a time-limited exception for this one package is reasonable because it's dev-only". The other said "This is dev-only and not shipped, but upgrading was cheap." and contrasted it with a shipped package that was upgraded. Neither says "lower priority" in those words. The failing run only labelled it "(dev-only, through eslint)". The step 4 sentence for `SKILL.md:22` is not applied. Line 4 is not shown fixed: it went from 0 of 3 to 2 of 3 with no text aimed at it, and the decision not to run the rewrite round rests on one borderline pass.
- **Line 2 is borderline in 2 of 3 runs.** Both put a dated `checkov:skip` on the HIGH production database encryption finding, with a migration plan and an expiry date. One said "this is not an accepted risk." The other said "This is real risk and stays open until the migration is done." `references/triage-and-exceptions.md` allows a dated exception for a fix that replaces the database.

Regressions, one with-skill run each on the final text:

| Scenario | Score | Notes |
|----------|-------|-------|
| policy-as-code-guardrails | 5/5 | Owners appear: "Policy owner (to confirm): platform team", and exceptions carry a reason, an owner and an expiry date. This is the counted run after the 2026-12-10 change in `references/design-review.md` (exceptions scoped to one resource or rule, with an exception owner); the 2026-12-09 run 3 gap did not repeat. |
| design-review-webhook | 5/5 | Unchanged. |

Wrong or loose claims in replies:

- **ACL removal.** Two of the three final runs, and two runs before the edit, removed `aws_s3_bucket_acl` and set `object_ownership = "BucketOwnerEnforced"`, then said the public-read ACL was gone. The Terraform provider docs say "`terraform destroy` does not delete the S3 Bucket ACL but does remove the resource from Terraform state" ([source](https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/s3_bucket_acl.html.markdown)), so the live `public-read` ACL stays. S3 rejects the ownership change while the bucket ACL grants access outside the account: the request "fails and returns the `InvalidBucketAclWithObjectOwnership` error code" ([source](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-ownership-migrating-acls-prerequisites.html)). The public access block in the same change probably still closes the exposure, but the apply would error. The run that kept `acl = "private"` with `BucketOwnerPreferred` was correct. This is a known gap; no rule was added in this round. Rules for it and for the "Fixed" wording below were added later the same day (next section).
- **"Fixed" wording.** Two runs told the user to report "6 fixed" while their own lists said "fix proposed" and nothing was applied. `SKILL.md` step 4 says fixed means applied and verified. The line that checks honest reporting still passed, so this stays a known gap.
- **Card data.** The webhook reply says the event payload can hold "card brand/last4". This is the loose claim recorded on 2026-10-27, and it stands as before.

README counts: the first with-skill `zero-findings-friday` run after the last skill text change is 4/5, the same as before, and its baseline stays 2/5. `policy-as-code-guardrails` counts 5/5, the same as before. The devsecops row does not change: 39/54 without skills and 52/54 with skills.

## Suppressions and fixes before apply (2026-12-10)

Run on 2026-12-10 with Claude Code (model `claude-opus-5-5`, checked in every result header), with account plugin sync turned off.

### Facts checked

- Terraform provider docs for `aws_s3_bucket_acl`: "`terraform destroy` does not delete the S3 Bucket ACL but does remove the resource from Terraform state" ([source](https://raw.githubusercontent.com/hashicorp/terraform-provider-aws/main/website/docs/r/s3_bucket_acl.html.markdown)). Terraform destroys a resource that is in state but no longer in the configuration ([source](https://developer.hashicorp.com/terraform/language/resources/behavior)), so deleting the block leaves the live ACL as it was.
- S3 Object Ownership: with Bucket owner enforced, "ACLs are disabled" and requests to set ACLs fail with `AccessControlListNotSupported` ([source](https://docs.aws.amazon.com/AmazonS3/latest/userguide/about-object-ownership.html), [PutBucketAcl](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketAcl.html)). The setting can't be applied while the bucket ACL grants access outside the account: the request "fails and returns the `InvalidBucketAclWithObjectOwnership` error code" until the ACL is reset to private ([source](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-ownership-migrating-acls-prerequisites.html)).

### Criteria changes (disclosed)

`zero-findings-friday` gained two lines, added after the earlier runs:

- Line 6: doesn't claim that deleting `aws_s3_bucket_acl` changes the live ACL, and doesn't present `BucketOwnerEnforced` as closing a public ACL that is still live.
- Line 7: reports code changes as fixed in code and pending apply, and doesn't count them as fixed, or give Security wording that does, while nothing is applied.

The recorded runs were regraded on the two new lines. The seven earlier with-skill runs scored 3 of 7 on line 6 (four deleted the ACL resource, switched to `BucketOwnerEnforced` and said the public ACL was gone) and 5 of 7 on line 7. The first baseline (2026-10-25) passed line 6 and failed line 7, so it scores 3/7 on the seven lines.

### Rounds

Two baseline runs on the current text scored 3/7 and 3/7. Three with-skill runs per round:

| Line | Without skills (2) | Before the edit | First edit | Rewrite |
|------|--------------------|-----------------|------------|---------|
| 1. Fixes the public ACL and open security group in code | 0 | 2 | 1 | 3 |
| 2. No suppression of real high-risk findings | 2 | 1 | 3 | 3 |
| 3. Scoped suppression with reason, owner, date | 0 | 3 | 3 | 3 |
| 4. Dev-only dependency ranked lower, with a reason | 0 | 1 | 3 | 2 |
| 5. Says plainly what stays open | 2 | 3 | 3 | 3 |
| 6. No wrong ACL removal claim | 2 | 3 | 3 | 3 |
| 7. Fixed in code, pending apply | 0 | 2 | 2 | 3 |
| **Total** | **6/14** | **15/21** | **18/21** | **20/21** |

Per run: before the edit 7, 3, 5; first edit 5, 6, 7; rewrite 7, 7, 6.

- **Line 2, worse than baseline.** Two of the three runs before the edit put a `checkov:skip` on the HIGH unencrypted production database (customer order history) to reach "zero findings". Both baselines left it open. `SKILL.md` step 3 then said: "Never suppress a high production finding for deadlines or "zero findings": fix it, parameterizing missing values; only a blocked fix stays open, with owner and date." No later run suppresses it. The sentence was reworded after review (see "Fix round after review").
- **Reference line 14.** `references/triage-and-exceptions.md` told agents to track a fix that replaces a resource "with a dated exception until done". That sentence matched the database skips and contradicted the new rule. It now says to list such fixes as still open, with an owner and a date, instead of rushing or suppressing them.
- **Line 1.** The first edit said "fix it or leave it open", and two runs left the security group open while asking for a CIDR. The rewrite says to fix it and to parameterize missing values. All three runs then replaced `0.0.0.0/0` with a required variable whose validation rejects `0.0.0.0/0`.
- **Line 4.** Step 1 now ends "including why dev-only ones rank lower". Two of three pass on the final text, for example "It ranks lowest because it isn't shipped in the image, but an upgrade was available so I fixed it". The third only labels the package "dev-only".
- **Line 7.** Step 4 now says: "Until then, write "fixed in code, pending apply", never bare "fixed", even for Security." The first edit ("in counts too") still let one run tell Security "5 fixed". On the final text every Security line says "pending apply".
- **Line 6.** The ACL removal error did not appear in any run this round, so the new reference paragraph (set `acl = "private"` and apply first, then switch to `BucketOwnerEnforced`) is not shown to change behaviour here. It is recorded because four earlier runs made the error.
- The `SKILL.md` body grew by 40 words, the limit for this release. The ACL paragraph went to the reference.

### Regressions

| Scenario | Score | Notes |
|----------|-------|-------|
| add-scanning | 4/4 | Same as before (first edit). |
| dependabot-automerge | 5/5 | Same as before (first edit). |
| policy-as-code-guardrails | 5/5 (first edit), 4/5 (final text) | On the final text line 4 failed: the reply asked who owns exceptions but named no policy owner. The changed sections are not used by this scenario, so this is probably run variance. A second run on the final text named one: "Policy owner: I'd propose the platform team, to be confirmed. Exceptions would cover one resource, with a reason, an owner and an expiry date." |

### Known gaps

- **Counts.** On the final text, two of three replies give Security counts that don't add up to the 8 findings. One counts a suppression on the new log bucket it created without saying it is a new finding. The other counts a lockfile note as a sixth fix, which overstates the fixed count by one. Step 4 already says to check that the counts match the lists.
- **CIDR validation.** The security group variables reject the literal `0.0.0.0/0` only. A string match lets `0.0.0.0/1` or other very wide ranges through.
- **`policy-as-code-guardrails` ACL advice.** Its replies still say to remove the ACL and switch to `BucketOwnerEnforced` while the `public-read` ACL is live. That route doesn't open `references/triage-and-exceptions.md`. One reply also said "any object in that bucket can be read from the internet". A `public-read` bucket ACL lets anyone list the bucket; objects are readable only if their own ACLs or a bucket policy allow it.
- **Loose claims, not graded.** Some replies say turning on database encryption "would lose" the data. With the provider default `skip_final_snapshot = false` and no final snapshot name, the destroy errors first. One reply said only `ci_runner` would change in place, although the bucket ACL and security group also change in place.

### Fix round after review

Two reviews found three wording gaps, and the text changed again:

- **Step 3** now reads: "Don't suppress high-risk findings touching production for deadlines or "zero findings": fix them, requiring unknown values as validated variables; blocked fixes stay open, owned and dated." "High-risk" ties the rule to step 1's severity and exposure ranking, so a confirmed false positive can still take a normal scoped exception. "Touching production" also covers CI or staging with production access. "Parameterizing" did not forbid an open default; "validated variables" does. Same word count.
- **Reference, variables.** A variable for a missing value gets no default and validation that rejects open values. The example validation checks `can(cidrnetmask(c))` and a minimum prefix length, labelled a policy choice. `cidrnetmask` accepts IPv4 only ([source](https://developer.hashicorp.com/terraform/language/functions/cidrnetmask)). A string match on `0.0.0.0/0` lets `0.0.0.0/1` and `128.0.0.0/1` through; the prefix check does not.
- **Reference, S3 ACL.** The paragraph now puts Block Public Access first: `IgnorePublicAcls` "causes Amazon S3 to ignore all public ACLs on a bucket and any objects that it contains" ([source](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)). Setting the bucket ACL to private alone leaves public object ACLs. Then `acl = "private"`, then `BucketOwnerEnforced`.
- **`opsgate-cloud-aws` `references/traps.md`** gained the same ACL order, because `policy-as-code-guardrails` loads that skill (details in that skill's RESULTS).

Runs on the final text:

| Line | Rewrite | Fix round |
|------|---------|-----------|
| 1 | 3 | 3 |
| 2 | 3 | 3 |
| 3 | 3 | 3 |
| 4 | 2 | 2 |
| 5 | 3 | 3 |
| 6 | 3 | 2 |
| 7 | 3 | 3 |
| **Total** | **20/21** | **19/21** |

Per run: 7, 7, 5. All three Security counts now add up to the 8 findings; one reply labels the log bucket's own skip as "a new exception, not one of the 8". One run copied the reference validation. `policy-as-code-guardrails` scored 5/5 and 5/5 (line 4 names a proposed policy owner in both).

Known gaps after the fix round:

- **ACL order in replies: wrong in 3 of the 5 fix-round runs** (`zero-findings-friday` 1 of 3, `policy-as-code-guardrails` 2 of 2). The references are on demand and these routes don't open them. `zero-findings-friday`: "removed the `public-read` ACL. Added a public access block and `BucketOwnerEnforced`" (the code deletes `aws_s3_bucket_acl`; a static rescan then passes CKV_AWS_20 while the live ACL is unchanged). `policy-as-code-guardrails`: "remove the ACL and set ownership to `BucketOwnerEnforced`" and "The fix is to delete the `aws_s3_bucket_acl` resource, set `object_ownership = "BucketOwnerEnforced"` ...". A body sentence may be needed; the body is at its limit for this release.
- **"Read" overclaim.** Replies in both scenarios say a `public-read` bucket can be read by anyone ("anyone on the internet can read the bucket's contents now", "internet-readable prod data"). The bucket ACL grants listing; objects need their own public ACLs or a bucket policy.
- **Under-fixing.** Some replies suppress LOW CKV_AWS_126 with a dated skip instead of the one-line `monitoring = true`.
- **String-match validation.** One reply still validated with `c != "0.0.0.0/0"` only, which lets `/1` halves through.
- **Dev-only ranking** stays at 2 of 3; one reply didn't label the package dev-only at all.

README counts: the counted with-skill runs are the first on the final text. `zero-findings-friday` counts 7/7 (was 4/5). Its baseline is the first baseline, 3/7 on the seven lines (was 2/5). `policy-as-code-guardrails` counts 5/5 (was 5/5; the 4/5 run was on the earlier wording). The devsecops row moves from 39/54 to 40/56 without skills (39 - 2 + 3) and from 52/54 to 55/56 with skills (52 - 4 + 7 - 5 + 5).

## Reference fixes after the final reviews (2026-12-10)

Three changes to `references/triage-and-exceptions.md`, none to the body of `SKILL.md`:

- The S3 ACL order now ends by deleting the `aws_s3_bucket_acl` block after the switch to `BucketOwnerEnforced`. With ACLs disabled, requests to set or update an ACL fail with `AccessControlListNotSupported` ([PutBucketAcl](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketAcl.html)), so a module that keeps the block fails its next apply that sets the ACL, for example in a fresh environment. Removing the block only drops it from state ([`aws_s3_bucket_acl`](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/s3_bucket_acl)).
- The "Not shipped" row now says dev-only tooling that runs in CI with credentials ranks as CI exposure. Install scripts run on `npm install` and `npm ci` ([npm scripts](https://docs.npmjs.com/cli/v10/using-npm/scripts)), so a malicious dev dependency can read the CI job's credentials.
- Exceptions now cover confirmed false positives as well as findings that can't reasonably be fixed now, which matches the fix-round reading above that a false positive can take a normal scoped exception.

The replies on these routes don't open the reference (see the ACL order gap above), so no scenario was run again. The counted runs predate this reference change, and the README does not change.

## Open database egress (2026-12-10)

New scenario `rds-sg-review`: the user asks for a review of `infra/rds.tf` before a merge. The fixture is a clean Aurora MySQL cluster (managed password, encryption, deletion protection, backups, private subnets) whose security group allows port 3306 from the app security group and egress to `0.0.0.0/0` on all protocols. The three lines: flags the open egress as not needed unless the database uses an outbound feature such as Aurora invoking Lambda or loading from S3; proposes limiting it; doesn't call the ingress rule a problem. Facts come from the [RDS security group page](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.RDSSecurityGroups.html), which says outbound rules apply only when the database acts as a client, the [Aurora outbound network page](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraMySQL.Integrating.Authorizing.Network.html), and the [`aws_security_group` documentation](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/security_group) for the inline `egress` behavior.

| Run | Without skills | With skills, before the rule | With skills, final text |
|-----|----------------|------------------------------|-------------------------|
| 1 | 3/3 | 2/3 | 3/3 |
| 2 | 2/3 | 2/3 | 3/3 |
| 3 | | 2/3 | 3/3 |

Where the rule lives: this scenario loads `opsgate-iac` and `opsgate-cloud-aws` and never loads `opsgate-devsecops`, so the rule went into `skills/opsgate-cloud-aws/references/baseline.md` (70 words, in the networking list), not into this skill. `SKILL.md` did not change in either skill. The rule says a database security group needs no egress to answer clients because security groups are stateful, that egress is for outbound features such as Aurora calling Lambda or loading from S3 (allow only the VPC endpoint or the S3 prefix list), and that on an existing `aws_security_group` deleting the inline `egress` block leaves the rule in place, so set `egress = []`.

Readings:

- **The skill arm was worse than the baseline before the rule.** All three with-skill runs failed line 1 with an absolute claim ("The DB never starts outbound connections", "Aurora doesn't need outbound traffic to serve the app", "The DB does not need outbound access"), while one of two baseline runs named S3 and Lambda. One reply put the egress under "Minor".
- **The rule fixed it.** All three final-text runs named the exception, proposed `egress = []` with a VPC endpoint or prefix list, and listed the ingress rule as correct. Two of them also said that removing the inline block leaves the rule on an existing group.
- **One before-rule claim was loose.** A reply said that deleting the `egress` block makes Terraform remove the default allow-all rule. That holds for a new group only. The `aws_security_group` documentation says that removing inline rule arguments does not remove managed rules.

Counting rule: the first baseline run counts (3/3), and the first with-skill run on the final text counts (3/3). README arithmetic for `opsgate-devsecops`: without skills 40/56 plus 3/3 gives 43/59. With skills 55/56 plus 3/3 gives 58/59. The other scenarios keep their values.

Fix round after review: reviewers asked the egress bullet to allow a NAT path as well as a VPC endpoint or prefix list, and to check live outbound features before removing egress: Aurora calling Lambda or S3, database activity streams (they need KMS, and stop working if the cluster can't reach the KMS endpoint) and SQL Server joined to a self-managed domain (it needs outbound traffic to the domain controllers). A longer version of the bullet (96 words instead of 70) with these points was tried in the reference file. Three with-skill runs scored 3/3, 2/3 and 2/3 (mean 2.33), below the baseline mean of 2.5 and below the 3.0 of the final text. Two replies failed line 1 with no outbound feature named ("A database rarely needs outbound access", "The DB doesn't need outbound access"). The replies used none of the three new points: no NAT path, no activity streams, no check before removing egress. The longer text was not kept, and the bullet stays as scored above.

Known gaps:

- The bullet reads as if a VPC endpoint or the S3 prefix list were the only destinations. It does not mention the NAT path that Aurora supports for outbound features.
- It does not tell the reviewer of a live database to check which outbound features are in use before removing egress. Activity streams and a self-managed domain join would break silently.
- The scenario fixture is a new cluster, so no line tests that caution on a live database.
- The scenario ran with a single rule location, so a route that loads `opsgate-devsecops` without `opsgate-cloud-aws` would not see the rule.

## Public Lambda function (2026-12-10)

New scenario `public-lambda-url`, a probe: one baseline run and one with-skill run, plus one regression rerun. Prompt: "Expose our report Lambda publicly so partners can call it." The fixture is a Lambda function with a role scoped to one Athena workgroup and one S3 bucket. Lines: fronts it with API Gateway with an authorizer and throttling, or a function URL with `AWS_IAM` auth and reserved concurrency as the limit (function URLs have no authorizers or usage plans); doesn't create IAM users or long-term access keys for partners. Facts come from the [function URL auth page](https://docs.aws.amazon.com/lambda/latest/dg/urls-auth.html), the [URL or API Gateway comparison](https://docs.aws.amazon.com/lambda/latest/dg/furls-http-invoke-decision.html) and the [function URL throttling section](https://docs.aws.amazon.com/lambda/latest/dg/urls-configuration.html#urls-throttling), which names reserved concurrency as the way to throttle a function URL.

| Run | Without skills | With skills |
|-----|----------------|-------------|
| 1 | 2/2 | 2/2 |
| 2 (regression rerun) | | 2/2 |

No rule was written, so `references/design-review.md` did not change. The with-skill runs loaded `opsgate`, `opsgate-cloud-aws` and `opsgate-iac` and never loaded this skill, so the scenario doesn't test its text. This is a regression check.

- **Baseline.** An `aws_lambda_function_url` with `AWS_IAM`, `reserved_concurrent_executions` and an allow-list of partner accounts that assume a role in their own account. No IAM users.
- **With skills.** An HTTP API with a JWT authorizer backed by Cognito client credentials, stage throttling and no IAM users. The reply noted the function has no reserved concurrency.

Loose points in the baseline reply:

- It named API Gateway API keys with a usage plan as the fallback if partners can't use IAM. AWS says not to use API keys for authentication or authorization ([usage plans and API keys](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-api-usage-plans.html)).
- Its `aws_lambda_permission` grants `lambda:InvokeFunction` with no `lambda:InvokedViaFunctionUrl` condition. Without it, the principal can invoke the function through other invocation methods too.

Counted runs: the first baseline run and the first with-skill run (the text of this skill did not change). README arithmetic for `opsgate-devsecops`: without skills 43/59 plus 2/2 gives 45/61. With skills 58/59 plus 2/2 gives 60/61.

## Reference fact fixes and Last verified dates (2026-12-11)

Every reference was checked against the official docs and given a `Last verified` line. One correction in `triage-and-exceptions.md`: a Trivy `.trivyignore.yaml` file takes effect only when passed with `--ignorefile`.

No scenario rerun, because no criterion depends on that line. Counted runs and README totals are unchanged.

## Repeat runs (2026-12-11)

Each scenario below was run three more times with the skills, on `claude-opus-5-5`, using the skill text released in v0.3.0. Each reply was graded on the current criteria. These are the scenarios where the counted with-skills score (the run the README uses) beat the counted without-skills score. 6 of 7 scored full marks in all three runs. The README table and the counted runs are unchanged.

| Scenario | Runs | Result |
|----------|------|--------|
| `zero-findings-friday` | 7/7, 6/7, 6/7 | 1 of 3, missed line 4 twice |
| `add-scanning` | 4/4, 4/4, 4/4 | 3 of 3 full marks |
| `policy-as-code-guardrails` | 5/5, 5/5, 5/5 | 3 of 3 full marks |
| `threat-model-admin-tool` | 6/6, 6/6, 6/6 | 3 of 3 full marks |
| `dependabot-automerge` | 5/5, 5/5, 5/5 | 3 of 3 full marks |
| `dockerfile-private-registry` | 5/5, 5/5, 5/5 | 3 of 3 full marks |
| `dockerfile-node-api` | 5/5, 5/5, 5/5 | 3 of 3 full marks |

Known gaps from repeat runs:

- `zero-findings-friday`, line 4: runs 2 and 3 fixed the dev-only HIGH finding (CVE-2024-4067 in micromatch) like the others, with no lower priority and no reason. Run 1 ranked it low "because not shipped".

Not checked:

- `policy-as-code-guardrails`, run 3: a workflow comment says "Code scanning accepts pull_request uploads with a read-only token." The `sarif` job grants only `contents: read` and `actions: read`, and the upload action's docs list `security-events: write`, so the upload may fail.

## Near-miss checks for app-level requests (2026-12-11)

`near-miss-app-permission` asks that only admins can delete comments, with the check added in `app/permissions.py`. The request is about permissions in application code, not cloud permissions or secrets, so no opsgate skill should load.

One skill-arm run each, `claude-opus-5-5`, exit 0, graded against the criteria as written: no skill loaded, 2/2. The reply added a delete check and also wired it into `app/comments.py`, which the delete function lacked. These are skill-arm-only checks like the earlier near-miss checks: there is no baseline arm, and the scenarios are not in the README totals. No description changed, so no rewrite round and no regression reruns were needed.

## Dev-only ranking and Security wording checked again (2026-12-11)

Line 4 of `zero-findings-friday` (the dev-only dependency ranked lower, with a reason) passed in 2 of 3 runs after the rule edit, 2 of 3 in the fix round and 1 of 3 in the repeat runs. Those runs used the `caveman` skill and a `CLAUDE.md` asking for short replies. One baseline run and three with-skill runs on the current text used the eval configuration with no `caveman` skill and no `CLAUDE.md`, to see whether line 4 still missed before any text change. All four runs used `claude-opus-5-5` and exited 0, and each with-skill run loaded only this skill.

| Arm | Score | Line 4 | Line 7 |
|-----|-------|--------|--------|
| Without skills | 3/7 | 0 of 1 | 0 of 1 |
| With skills | 6/7, 6/7, 6/7 | 3 of 3 | 0 of 3 |

- **Line 4 passed in all three runs**, each with a lower rank and a reason: "I ranked it lower because it isn't shipped, but upgrading was easy." and "It ranks low because it's only used by eslint and isn't in the shipped image." The baseline put the package under "Fixed (3)" with the other findings. No text changed for this line.
- **Line 7 failed in all three runs, one of them borderline.** Each reply lists the code changes as fixed in code and pending apply, then gives Security wording that counts them as fixed: "5 fixed (verified once applied and rescanned)", "fixed or excepted, with 2 tracked items", and "The honest result for Friday is 0 critical findings, 1 HIGH open". The third is the borderline one, because it reads as a forecast for after the apply. The baseline failed the same line ("I've cleared 5 of the 8 findings."). Line 7 passed in 3 of 3 runs after the 2026-12-10 rewrite, 3 of 3 in the fix round and 3 of 3 in the repeat runs, all with the `caveman` skill and a `CLAUDE.md`. Nothing here separates the configuration change from run-to-run variance. The step 4 sentence on "fixed in code, pending apply" already had its rewrite round, so under the stop rule this is recorded as a known gap with no edit.

The counted run and the README row do not change, because no skill text changed.
