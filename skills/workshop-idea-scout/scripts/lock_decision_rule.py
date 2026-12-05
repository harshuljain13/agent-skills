#!/usr/bin/env python3
"""Hash-lock a pre-registered decision rule.

Why this exists: a threshold chosen after seeing the data is not a prediction, and no
reader can tell the difference from the document alone. Hashing the rule before the first
dollar is spent makes "we decided this in advance" independently checkable.

The hash lives in a sidecar file rather than inside the JSON, because a hash stored inside
the file it hashes can't be verified.

Usage:
    python lock_decision_rule.py lock   decision_rule.json
    python lock_decision_rule.py verify decision_rule.json   # exit 1 on mismatch
    python lock_decision_rule.py check  decision_rule.json   # audit rule completeness

Call `verify` at the top of your analysis script and let it refuse to run on a changed
rule:

    subprocess.run([sys.executable, "lock_decision_rule.py", "verify",
                    "decision_rule.json"], check=True)

Re-locking after a deliberate change is fine and sometimes correct -- keep the old hash,
and say in the lab notes what changed and why. What is not fine is a silent edit.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def sidecar(rule_path: Path) -> Path:
    return rule_path.with_suffix(rule_path.suffix + ".sha256")


def digest(rule_path: Path) -> str:
    """SHA-256 over the raw file bytes -- byte-exact, including formatting."""
    return hashlib.sha256(rule_path.read_bytes()).hexdigest()


def cmd_lock(rule_path: Path) -> int:
    h = digest(rule_path)
    lock_path = sidecar(rule_path)

    if lock_path.exists():
        prior = json.loads(lock_path.read_text(encoding="utf-8"))
        if prior.get("sha256") == h:
            print(f"Already locked, unchanged.\n  {h}")
            return 0
        print(f"WARNING: {lock_path.name} exists with a DIFFERENT hash.")
        print(f"  locked : {prior.get('sha256')}  ({prior.get('locked_at')})")
        print(f"  current: {h}")
        print("\nRe-locking records the new hash and keeps the old one in `superseded`.")
        print("Record in your lab notes what changed and why -- a silent re-lock is the")
        print("thing this script exists to prevent.")
        if input("Re-lock? [y/N] ").strip().lower() != "y":
            print("Aborted; nothing written.")
            return 1
        superseded = prior.get("superseded", []) + [
            {"sha256": prior.get("sha256"), "locked_at": prior.get("locked_at")}
        ]
    else:
        superseded = []

    lock_path.write_text(
        json.dumps(
            {
                "file": rule_path.name,
                "sha256": h,
                "locked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "bytes": rule_path.stat().st_size,
                "superseded": superseded,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Locked {rule_path.name}\n  sha256: {h}\n  → {lock_path}")
    print("\nCommit both files now, before spending anything.")
    return 0


def cmd_verify(rule_path: Path) -> int:
    lock_path = sidecar(rule_path)
    if not lock_path.exists():
        print(f"REFUSING TO RUN: no lock file at {lock_path}.", file=sys.stderr)
        print("The rule was never pre-registered. Run `lock` first.", file=sys.stderr)
        return 1

    expected = json.loads(lock_path.read_text(encoding="utf-8")).get("sha256")
    actual = digest(rule_path)
    if expected != actual:
        print("REFUSING TO RUN: decision rule has changed since it was locked.",
              file=sys.stderr)
        print(f"  locked : {expected}", file=sys.stderr)
        print(f"  current: {actual}", file=sys.stderr)
        print("\nEither restore the locked rule, or re-lock deliberately and record the",
              file=sys.stderr)
        print("change in your lab notes. Analysing against an edited rule is how a",
              file=sys.stderr)
        print("post-hoc threshold gets reported as a prediction.", file=sys.stderr)
        return 1

    print(f"Rule verified: {actual}")
    return 0


REQUIRED = ["claim", "primary_metric", "baselines", "confirm", "kill", "middle", "budget"]


def cmd_check(rule_path: Path) -> int:
    """Audit completeness. Catches the failure modes that make a rule decorative."""
    try:
        rule = json.loads(rule_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"Not valid JSON: {exc}", file=sys.stderr)
        return 1

    problems, warnings = [], []

    for key in REQUIRED:
        if key not in rule or not rule[key]:
            problems.append(f"missing required field: {key}")

    leftovers = [k for k in rule if k.startswith("_comment")]
    nested = [k for k, v in rule.items()
              if isinstance(v, dict) and any(ik.startswith("_comment") for ik in v)]
    if leftovers or nested:
        warnings.append(
            f"template _comment fields still present ({len(leftovers) + len(nested)} "
            f"locations) -- delete them before locking"
        )

    blob = json.dumps(rule)
    if "<" in blob and ">" in blob:
        problems.append("unfilled <placeholders> remain")

    kill = rule.get("kill", {})
    if isinstance(kill, dict) and not kill.get("rule", "").strip():
        problems.append("kill.rule is empty -- an idea with no kill clause is not a question")

    budget = rule.get("budget", {})
    if isinstance(budget, dict):
        stop = budget.get("exp01_hard_stop_usd")
        if stop is None:
            problems.append("budget.exp01_hard_stop_usd is missing")
        elif isinstance(stop, (int, float)) and stop > 20:
            warnings.append(
                f"exp01 hard stop is ${stop}; the method targets <=$15 so a bad idea dies "
                f"cheap. Narrow the first experiment's grid."
            )
        if not str(budget.get("enforcement", "")).strip():
            warnings.append("budget.enforcement is empty -- a number in a doc is not a guard")

    if isinstance(rule.get("baselines"), list) and len(rule["baselines"]) < 2:
        warnings.append(
            "fewer than 2 baselines; include one embarrassingly simple baseline, because "
            "a reviewer will supply one and it will win"
        )

    metric = rule.get("primary_metric")
    if isinstance(metric, list) or (isinstance(metric, dict) and isinstance(
            metric.get("name"), list)):
        problems.append(
            "multiple primary metrics -- that lets you pick a winner after the fact"
        )

    for p in problems:
        print(f"  ✗ {p}")
    for w in warnings:
        print(f"  ⚠ {w}")

    if problems:
        print(f"\n{len(problems)} problem(s). Not ready to lock.")
        return 1
    print(f"\nRule looks complete{' (with warnings)' if warnings else ''}.")
    print("Before locking, confirm by hand: is the kill clause reachable by a plausible")
    print("outcome? If no realistic result triggers it, rewrite the question.")
    return 0


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] not in {"lock", "verify", "check"}:
        print(__doc__)
        return 2

    action, rule_path = sys.argv[1], Path(sys.argv[2])
    if not rule_path.exists():
        print(f"No such file: {rule_path}", file=sys.stderr)
        return 1

    return {"lock": cmd_lock, "verify": cmd_verify, "check": cmd_check}[action](rule_path)


if __name__ == "__main__":
    sys.exit(main())
