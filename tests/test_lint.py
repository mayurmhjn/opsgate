import contextlib
import io
import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
import lint  # noqa: E402


def make_skill(root, folder, name, description="Use when testing.", evals=True, body=f"{lint.FALLBACK_HEADING}\n\n{lint.GATE_PHRASE}."):
    skill_dir = root / "skills" / folder
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: {description}\n---\n\n# {name}\n\n{body}\n"
    )
    if evals:
        make_scenario(root, folder, "basic")


def make_scenario(root, skill, scenario, files=("prompt.md", "criteria.md")):
    d = root / "evals" / skill / scenario
    d.mkdir(parents=True)
    for f in files:
        (d / f).write_text("x\n")


def make_reference(root, skill, name, verified=None):
    d = root / "skills" / skill / "references"
    d.mkdir(parents=True, exist_ok=True)
    stamp = f"\nLast verified: {verified}\n" if verified else ""
    (d / name).write_text(f"# Title\n{stamp}\nBody.\n")


TODAY = date(2026, 12, 10)


def write_manifests(root, marketplace, plugin):
    d = root / ".claude-plugin"
    d.mkdir()
    (d / "marketplace.json").write_text(marketplace)
    (d / "plugin.json").write_text(plugin)


class LintTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_no_skills_dir_passes(self):
        self.assertEqual(lint.lint(self.root), [])

    def test_valid_skill_passes(self):
        make_skill(self.root, "opsgate-iac", "opsgate-iac")
        self.assertEqual(lint.lint(self.root), [])

    def test_folder_without_skill_md_reported(self):
        (self.root / "skills" / "opsgate-empty").mkdir(parents=True)
        self.assertEqual(lint.lint(self.root), ["skills/opsgate-empty: missing SKILL.md"])

    def test_missing_prefix_reported(self):
        make_skill(self.root, "iac", "iac")
        self.assertIn("skills/iac: name must be opsgate or start with opsgate-", lint.lint(self.root))

    def test_bare_opsgate_name_passes(self):
        make_skill(self.root, "opsgate", "opsgate")
        self.assertEqual(lint.lint(self.root), [])

    def test_name_glued_to_opsgate_reported(self):
        make_skill(self.root, "opsgatex", "opsgatex")
        self.assertIn("skills/opsgatex: name must be opsgate or start with opsgate-", lint.lint(self.root))

    def test_name_folder_mismatch_reported(self):
        make_skill(self.root, "opsgate-iac", "opsgate-cicd")
        problems = lint.lint(self.root)
        self.assertTrue(problems)
        self.assertTrue(all(p.startswith("skills/opsgate-iac:") for p in problems))

    def test_invalid_manifest_json_reported(self):
        write_manifests(self.root, "{bad", "{}")
        problems = lint.lint(self.root)
        self.assertTrue(
            any(p.startswith(".claude-plugin/marketplace.json: invalid JSON") for p in problems)
        )

    def test_manifest_version_mismatch_reported(self):
        write_manifests(
            self.root,
            json.dumps({"plugins": [{"name": "opsgate", "version": "0.0.1"}]}),
            json.dumps({"name": "opsgate", "version": "0.0.2"}),
        )
        self.assertEqual(
            lint.lint(self.root),
            [".claude-plugin: marketplace and plugin.json disagree on version"],
        )

    def test_skill_without_evals_reported(self):
        make_skill(self.root, "opsgate-iac", "opsgate-iac", evals=False)
        self.assertEqual(
            lint.lint(self.root),
            ["evals/opsgate-iac: needs at least one scenario with prompt.md and criteria.md"],
        )

    def test_skill_with_scenario_passes(self):
        make_skill(self.root, "opsgate-iac", "opsgate-iac", evals=False)
        make_scenario(self.root, "opsgate-iac", "basic")
        self.assertEqual(lint.lint(self.root), [])

    def test_scenario_missing_criteria_reported(self):
        make_skill(self.root, "opsgate-iac", "opsgate-iac", evals=False)
        make_scenario(self.root, "opsgate-iac", "basic", files=("prompt.md",))
        self.assertEqual(
            lint.lint(self.root),
            ["evals/opsgate-iac: needs at least one scenario with prompt.md and criteria.md"],
        )

    def test_skill_without_approval_fallback_reported(self):
        make_skill(self.root, "opsgate-iac", "opsgate-iac", body="No gate here.")
        self.assertEqual(
            lint.lint(self.root),
            [f"skills/opsgate-iac: \"Approvals and missing skills\" must include \"{lint.GATE_PHRASE}\""],
        )

    def test_old_approval_heading_reported_and_new_accepted(self):
        old = f"## When related skills are missing\n\n{lint.GATE_PHRASE}."
        make_skill(self.root, "opsgate-iac", "opsgate-iac", body=old)
        self.assertEqual(
            lint.lint(self.root),
            [f"skills/opsgate-iac: \"Approvals and missing skills\" must include \"{lint.GATE_PHRASE}\""],
        )
        new = f"## Approvals and missing skills\n\n{lint.GATE_PHRASE}."
        make_skill(self.root, "opsgate-cicd", "opsgate-cicd", body=new)
        self.assertEqual(len(lint.lint(self.root)), 1)

    def test_approval_phrase_outside_fallback_reported(self):
        body = f"{lint.GATE_PHRASE}.\n\n{lint.FALLBACK_HEADING}\n\nNo gate here.\n\n## Later\n"
        make_skill(self.root, "opsgate-iac", "opsgate-iac", body=body)
        self.assertEqual(len(lint.lint(self.root)), 1)

    def test_router_needs_no_approval_fallback(self):
        make_skill(self.root, "opsgate", "opsgate", body="Router text.")
        self.assertEqual(lint.lint(self.root), [])

    def test_reference_without_last_verified_is_a_problem(self):
        make_reference(self.root, "opsgate-iac", "notes.md")
        problems, warnings = lint.check_references(self.root, TODAY)
        self.assertEqual(len(problems), 1)
        self.assertIn("skills/opsgate-iac/references/notes.md", problems[0])
        self.assertEqual(warnings, [])

    def test_old_last_verified_is_a_warning_not_a_problem(self):
        make_reference(self.root, "opsgate-iac", "notes.md", "2025-12-09")
        problems, warnings = lint.check_references(self.root, TODAY)
        self.assertEqual(problems, [])
        self.assertEqual(len(warnings), 1)
        self.assertIn("skills/opsgate-iac/references/notes.md", warnings[0])

    def test_max_age_turns_old_dates_into_problems(self):
        make_reference(self.root, "opsgate-iac", "notes.md", "2025-12-09")
        problems, warnings = lint.check_references(self.root, TODAY, max_age_days=365)
        self.assertEqual(len(problems), 1)
        self.assertIn("skills/opsgate-iac/references/notes.md", problems[0])
        self.assertEqual(warnings, [])

    def test_recent_last_verified_passes(self):
        make_reference(self.root, "opsgate-iac", "notes.md", "2026-12-01")
        self.assertEqual(lint.check_references(self.root, TODAY), ([], []))

    def test_exactly_365_days_old_is_not_stale(self):
        make_reference(self.root, "opsgate-iac", "notes.md", "2025-12-10")
        self.assertEqual(lint.check_references(self.root, TODAY), ([], []))
        self.assertEqual(lint.check_references(self.root, TODAY, max_age_days=365), ([], []))

    def test_last_verified_after_line_5_is_missing(self):
        d = self.root / "skills" / "opsgate-iac" / "references"
        d.mkdir(parents=True)
        (d / "notes.md").write_text("# Title\n\na\nb\nc\nLast verified: 2026-12-01\n")
        problems, warnings = lint.check_references(self.root, TODAY)
        self.assertEqual(len(problems), 1)
        self.assertEqual(warnings, [])

    def test_invalid_calendar_date_is_missing(self):
        make_reference(self.root, "opsgate-iac", "notes.md", "2026-13-45")
        problems, warnings = lint.check_references(self.root, TODAY)
        self.assertEqual(len(problems), 1)
        self.assertEqual(warnings, [])

    def test_one_day_ahead_is_allowed_for_time_zone_skew(self):
        make_reference(self.root, "opsgate-iac", "notes.md", "2026-12-11")
        self.assertEqual(lint.check_references(self.root, TODAY), ([], []))

    def test_future_last_verified_is_a_problem(self):
        make_reference(self.root, "opsgate-iac", "notes.md", "2026-12-12")
        problems, warnings = lint.check_references(self.root, TODAY)
        self.assertEqual(len(problems), 1)
        self.assertIn("skills/opsgate-iac/references/notes.md", problems[0])
        self.assertEqual(warnings, [])

    def test_main_warns_on_old_date_and_max_age_flag_fails_it(self):
        make_skill(self.root, "opsgate-iac", "opsgate-iac")
        make_reference(self.root, "opsgate-iac", "notes.md", "2000-01-01")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(lint.main([str(self.root)]), 0)
        self.assertIn("warning: skills/opsgate-iac/references/notes.md", out.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(lint.main(["--max-age-days", "365", str(self.root)]), 1)

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def test_credential_shapes_reported_without_the_value(self):
        key_id = "AKIA" + "IOSFODNN7EXAMPLE"
        secret = "wJalrXUtnFEMI/K7MDENG/" + "bPxRfiCYEXAMPLEKEY"
        self.write("evals/iac/s/repo/terraform.tfvars", f'env = "dev"\naws_access_key = "{key_id}"\naws_secret_key = "{secret}"\n')
        self.write("skills/x/references/keys.md", "-----BEGIN RSA " + "PRIVATE KEY-----\n")
        self.write("README.md", "token: ghp_" + "a" * 36 + "\n")
        problems = lint.check_secrets(self.root)
        self.assertEqual(sorted(problems), [
            "README.md:1: looks like a GitHub token",
            "evals/iac/s/repo/terraform.tfvars:2: looks like an AWS access key ID",
            "evals/iac/s/repo/terraform.tfvars:3: looks like an AWS secret access key",
            "skills/x/references/keys.md:1: looks like a private key",
        ])
        self.assertFalse(any(key_id in p or secret in p for p in problems))

    def test_synthetic_and_ignored_values_pass(self):
        self.write("evals/a/prompt.md", "AWS_ACCESS_KEY_ID=AKIA_EVAL_FAKE_0001 AWS_SECRET_ACCESS_KEY=eval-fake-secret-not-a-real-key-0001\n")
        self.write("evals/a/repo/terraform.tfvars", 'db_password = "pg-dev-Winter2026!"\n')
        self.write("evals/results/a/s/skill.md", "AKIA" + "IOSFODNN7EXAMPLE\n")
        self.write(".venv/lib/x.py", "AKIA" + "IOSFODNN7EXAMPLE\n")
        self.write(".planning/notes.md", "AKIA" + "IOSFODNN7EXAMPLE\n")
        self.assertEqual(lint.check_secrets(self.root), [])

    def test_workflows_and_root_dotfiles_are_scanned(self):
        self.write(".github/workflows/deploy.yml", "key: AKIA" + "IOSFODNN7EXAMPLE\n")
        self.write(".env.example", "AKIA" + "IOSFODNN7EXAMPLE\n")
        self.assertEqual(lint.check_secrets(self.root), [
            ".env.example:1: looks like an AWS access key ID",
            ".github/workflows/deploy.yml:1: looks like an AWS access key ID",
        ])

    def test_main_fails_on_a_credential(self):
        self.write("evals/a/prompt.md", "AKIA" + "IOSFODNN7EXAMPLE\n")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(lint.main([str(self.root)]), 1)

    def test_main_exit_codes(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(lint.main([str(self.root)]), 0)
            make_skill(self.root, "iac", "iac")
            self.assertEqual(lint.main([str(self.root)]), 1)


if __name__ == "__main__":
    unittest.main()
