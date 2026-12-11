"""Check skill folders, their evals and plugin manifests before a release.

Usage: python scripts/lint.py [repo-root] [--max-age-days N]
"""

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

from skills_ref import read_properties, validate

ROUTER = "opsgate"
PREFIX = ROUTER + "-"
# Each skill must keep the approval gate when installed without the router.
FALLBACK_HEADING = "## Approvals and missing skills"
GATE_PHRASE = "Blanket pre-approvals don't count"
VERIFIED = re.compile(r"^Last verified: (\d{4}-\d{2}-\d{2})$")
VERIFIED_LINES = 5
DEFAULT_MAX_AGE_DAYS = 365
# Fixtures must use made-up values that don't match a real credential format, such as AKIA_EVAL_FAKE_0001.
# Example keys from vendor docs still match, and GitHub push protection may block them.
SECRET_PATTERNS = [
    (re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"), "an AWS access key ID"),
    (re.compile(r"(?i)secret[a-z_]*[\"']?\s*[=:]\s*[\"']?[A-Za-z0-9/+]{40}(?![A-Za-z0-9/+])"), "an AWS secret access key"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "a private key"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36}\b|\bgithub_pat_[A-Za-z0-9_]{22,}"), "a GitHub token"),
]
# Hidden folders at the repo root are local (.git, .venv and the like), except these two.
SECRET_SCAN_HIDDEN = {".github", ".claude-plugin"}
SECRET_SKIP = {"evals/results", "node_modules"}


def lint_skills(root):
    problems = []
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        return problems, []
    names = []
    for skill_dir in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
        rel = f"skills/{skill_dir.name}"
        if not (skill_dir / "SKILL.md").is_file():
            problems.append(f"{rel}: missing SKILL.md")
            continue
        names.append(skill_dir.name)
        errors = validate(skill_dir)
        problems += [f"{rel}: {e}" for e in errors]
        name = None if errors else read_properties(skill_dir).name
        if name is not None and name != ROUTER and not name.startswith(PREFIX):
            problems.append(f"{rel}: name must be {ROUTER} or start with {PREFIX}")
        text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        fallback = text.split(FALLBACK_HEADING, 1)[1].split("\n## ", 1)[0] if FALLBACK_HEADING in text else ""
        if skill_dir.name != ROUTER and GATE_PHRASE not in fallback:
            problems.append(f"{rel}: \"{FALLBACK_HEADING[3:]}\" must include \"{GATE_PHRASE}\"")
    return problems, names


def lint_evals(root, skill_names):
    problems = []
    for name in skill_names:
        evals_dir = root / "evals" / name
        if not any((d / "prompt.md").is_file() and (d / "criteria.md").is_file() for d in evals_dir.glob("*/")):
            problems.append(f"evals/{name}: needs at least one scenario with prompt.md and criteria.md")
    return problems


def lint_manifests(root):
    plugin_dir = root / ".claude-plugin"
    if not plugin_dir.is_dir():
        return []
    problems = []
    data = {}
    for name in ("marketplace.json", "plugin.json"):
        try:
            data[name] = json.loads((plugin_dir / name).read_text())
        except (OSError, json.JSONDecodeError) as e:
            problems.append(f".claude-plugin/{name}: invalid JSON: {e}")
    if problems:
        return problems
    listed = (data["marketplace.json"].get("plugins") or [{}])[0]
    for field in ("name", "version"):
        if listed.get(field) != data["plugin.json"].get(field):
            problems.append(f".claude-plugin: marketplace and plugin.json disagree on {field}")
    return problems


def check_references(root, today, max_age_days=None):
    """Return (problems, warnings) for the "Last verified" line of each reference file.

    A date more than a day in the future is a problem. A date older than max_age_days is a problem; with
    no max_age_days it is a warning once it passes DEFAULT_MAX_AGE_DAYS.
    """
    problems, warnings = [], []
    for ref in sorted((root / "skills").glob("*/references/*.md")):
        rel = ref.relative_to(root).as_posix()
        head = ref.read_text(encoding="utf-8").splitlines()[:VERIFIED_LINES]
        match = next((m for m in map(VERIFIED.match, head) if m), None)
        try:
            verified = date.fromisoformat(match.group(1)) if match else None
        except ValueError:
            verified = None
        if verified is None:
            problems.append(f"{rel}: needs a valid \"Last verified: YYYY-MM-DD\" line in its first {VERIFIED_LINES} lines")
            continue
        age = (today - verified).days
        if age < -1:  # one day of slack: CI runs in UTC, authors in other time zones
            problems.append(f"{rel}: last verified {verified} is in the future")
        elif max_age_days is not None and age > max_age_days:
            problems.append(f"{rel}: last verified {verified}, {age} days ago (limit {max_age_days})")
        elif max_age_days is None and age > DEFAULT_MAX_AGE_DAYS:
            warnings.append(f"{rel}: last verified {verified}, {age} days ago")
    return problems, warnings


def check_secrets(root):
    """Report lines that look like real credentials, without printing the value."""
    problems = []
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root).as_posix()
        top = path.relative_to(root).parts[0]
        local = top.startswith(".") and top not in SECRET_SCAN_HIDDEN and path.parent != root
        skipped = any(rel.startswith(s + "/") for s in SECRET_SKIP) or "__pycache__" in path.parts
        if not path.is_file() or local or skipped:
            continue
        text = path.read_bytes().decode("utf-8", errors="ignore")
        for number, line in enumerate(text.splitlines(), 1):
            for pattern, kind in SECRET_PATTERNS:
                if pattern.search(line):
                    problems.append(f"{rel}:{number}: looks like {kind}")
    return problems


def lint(root):
    problems, names = lint_skills(root)
    return problems + lint_evals(root, names) + lint_manifests(root) + check_secrets(root)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check skill folders, their evals and plugin manifests.")
    parser.add_argument("root", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("--max-age-days", type=int, metavar="N", help="treat a Last verified date older than N days as a problem")
    args = parser.parse_args(argv)
    ref_problems, warnings = check_references(args.root, date.today(), args.max_age_days)
    problems = lint(args.root) + ref_problems
    for p in problems:
        print(p)
    for w in warnings:
        print(f"warning: {w}")
    print(f"{len(lint_skills(args.root)[1])} skills checked")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
