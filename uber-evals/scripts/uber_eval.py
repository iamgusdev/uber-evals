#!/usr/bin/env python3
"""Helper CLI for linting skills, blinding A/B trials, and summarizing paired eval scores."""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

VALID_STATUSES = {"pass", "fail", "unknown", "not_run"}
MAX_SKILL_LINES = 500


def _parse_frontmatter(text: str) -> dict[str, str]:
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    if not match:
        return {}
    data: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line and not line.lstrip().startswith("#"):
            key, val = line.split(":", 1)
            data[key.strip()] = val.strip().strip('"').strip("'")
    return data


def cmd_lint(target: Path) -> None:
    """Validate SKILL.md frontmatter, 500-line budget, and referenced relative files."""
    skill_file = target / "SKILL.md" if target.is_dir() else target
    skill_dir = skill_file.parent
    errors: list[str] = []
    warnings: list[str] = []

    if not skill_file.is_file():
        print(json.dumps({"ok": False, "errors": [f"Missing file: {skill_file}"], "warnings": []}, indent=2))
        sys.exit(1)

    text = skill_file.read_text(encoding="utf-8")
    lines = text.splitlines()
    line_count = len(lines)
    if line_count > MAX_SKILL_LINES:
        errors.append(f"SKILL.md has {line_count} lines; limit is {MAX_SKILL_LINES}.")

    fm = _parse_frontmatter(text)
    if not fm.get("name"):
        errors.append("Frontmatter missing non-empty 'name'.")
    if not fm.get("description"):
        errors.append("Frontmatter missing non-empty 'description'.")
    elif len(fm["description"]) < 20:
        warnings.append("Description is shorter than 20 chars; auto-trigger accuracy may suffer.")

    for ref in re.findall(r"\]\(([^)]+)\)", text):
        if ref.startswith(("http://", "https://", "#", "mailto:")):
            continue
        clean_ref = ref.split("#", 1)[0]
        if clean_ref and not (skill_dir / clean_ref).exists():
            errors.append(f"Broken relative link: {clean_ref}")

    for script_ref in re.findall(r"`((?:scripts|references)/[A-Za-z0-9_./-]+)`", text):
        if not (skill_dir / script_ref).exists():
            errors.append(f"Missing referenced path: {script_ref}")

    report = {
        "ok": len(errors) == 0,
        "skill": str(skill_file),
        "lines": line_count,
        "errors": errors,
        "warnings": warnings,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors:
        sys.exit(1)


def cmd_blind(trials_path: Path, out_dir: Path, seed: int | None) -> None:
    """Strip arm labels and shuffle trials into blind.json and reveal.json."""
    trials = json.loads(trials_path.read_text(encoding="utf-8"))
    if not isinstance(trials, list) or not trials:
        raise ValueError("trials.json must be a non-empty JSON array.")

    indices = list(range(len(trials)))
    rng = random.Random(seed)
    rng.shuffle(indices)

    blind_items: list[dict[str, Any]] = []
    reveal_map: dict[str, dict[str, Any]] = {}

    for seq, idx in enumerate(indices, start=1):
        trial = trials[idx]
        sample_id = f"S{seq}"
        case_id = str(trial["case_id"])
        arm = str(trial["arm"]).upper()
        if arm not in {"A", "B"}:
            raise ValueError(f"Invalid arm {arm!r} for case {case_id!r}; expected 'A' or 'B'.")

        blind_items.append(
            {
                "sample_id": sample_id,
                "case_id": case_id,
                "output": trial.get("output", ""),
                "trace": trial.get("trace", ""),
            }
        )
        reveal_map[sample_id] = {
            "case_id": case_id,
            "arm": arm,
            "tool_calls": trial.get("tool_calls"),
            "tool_errors": trial.get("tool_errors"),
            "duration_ms": trial.get("duration_ms"),
            "cost": trial.get("cost"),
        }

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "blind.json").write_text(
        json.dumps(blind_items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (out_dir / "reveal.json").write_text(
        json.dumps(reveal_map, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Wrote {len(blind_items)} blinded samples to {out_dir}")


def _score_value(status: str) -> int | None:
    if status == "pass":
        return 1
    if status == "fail":
        return 0
    return None


def _avg_metric(items: list[dict[str, Any]], key: str) -> float | None:
    vals = [x[key] for x in items if isinstance(x.get(key), (int, float))]
    if not vals:
        return None
    return round(sum(vals) / len(vals), 4 if key == "cost" else 2)


def cmd_summarize(scores_path: Path, reveal_path: Path) -> None:
    """Compute per-arm pass rates, paired wins/ties/losses, and comparable trajectory metrics."""
    scores_raw = json.loads(scores_path.read_text(encoding="utf-8"))
    reveal_map = json.loads(reveal_path.read_text(encoding="utf-8"))

    by_arm: dict[str, list[dict[str, Any]]] = {"A": [], "B": []}
    by_case: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(lambda: {"A": [], "B": []})
    seen_samples: set[str] = set()

    for entry in scores_raw:
        sid = str(entry["sample_id"])
        if sid in seen_samples:
            raise ValueError(f"Duplicate sample_id {sid!r} in scores.json.")
        seen_samples.add(sid)
        if sid not in reveal_map:
            raise ValueError(f"Sample {sid!r} missing from reveal.json.")
        meta = reveal_map[sid]
        arm = meta["arm"]
        case_id = meta["case_id"]

        outcome = str(entry["outcome"]).lower()
        process = str(entry["process"]).lower()
        if outcome not in VALID_STATUSES or process not in VALID_STATUSES:
            raise ValueError(f"Invalid status in {sid!r}: outcome={outcome!r}, process={process!r}")

        merged = {
            **meta,
            "sample_id": sid,
            "outcome": outcome,
            "process": process,
            "critical": bool(entry.get("critical", False)),
        }
        by_arm[arm].append(merged)
        by_case[case_id][arm].append(merged)

    unscored_samples = sorted(sid for sid in reveal_map if sid not in seen_samples)

    arm_summary: dict[str, Any] = {}
    for arm in ("A", "B"):
        items = by_arm[arm]
        out_elig = [x for x in items if _score_value(x["outcome"]) is not None]
        proc_elig = [x for x in items if _score_value(x["process"]) is not None]
        arm_summary[arm] = {
            "total": len(items),
            "outcome_pass": f"{sum(_score_value(x['outcome']) or 0 for x in out_elig)}/{len(out_elig)}",
            "process_pass": f"{sum(_score_value(x['process']) or 0 for x in proc_elig)}/{len(proc_elig)}",
            "critical_errors": sum(1 for x in items if x["critical"]),
            "avg_tool_calls": _avg_metric(items, "tool_calls"),
            "avg_tool_errors": _avg_metric(items, "tool_errors"),
            "avg_duration_ms": _avg_metric(items, "duration_ms"),
            "avg_cost": _avg_metric(items, "cost"),
        }

    wins = ties = losses = incomparable = 0
    for arms in by_case.values():
        a_list = arms["A"]
        b_list = arms["B"]
        pair_count = max(len(a_list), len(b_list))
        for idx in range(pair_count):
            if idx >= len(a_list) or idx >= len(b_list):
                incomparable += 1
                continue
            a_item, b_item = a_list[idx], b_list[idx]
            a_out, a_proc = _score_value(a_item["outcome"]), _score_value(a_item["process"])
            b_out, b_proc = _score_value(b_item["outcome"]), _score_value(b_item["process"])
            if None in (a_out, a_proc, b_out, b_proc):
                incomparable += 1
                continue
            a_total = (a_out or 0) + (a_proc or 0)
            b_total = (b_out or 0) + (b_proc or 0)
            if b_total > a_total:
                wins += 1
            elif b_total < a_total:
                losses += 1
            else:
                ties += 1

    result = {
        "arms": arm_summary,
        "paired_b_vs_a": {
            "wins": wins,
            "ties": ties,
            "losses": losses,
            "incomparable": incomparable,
        },
        "unscored_samples": unscored_samples,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Uber Evals helper CLI.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_lint = sub.add_parser("lint", help="Validate a target SKILL.md and its references.")
    p_lint.add_argument("target", type=Path, help="Path to skill directory or SKILL.md.")

    p_blind = sub.add_parser("blind", help="Strip arm labels and shuffle trials.")
    p_blind.add_argument("trials", type=Path, help="Input trials JSON array.")
    p_blind.add_argument("--out-dir", type=Path, default=Path("."), help="Output directory.")
    p_blind.add_argument("--seed", type=int, default=None, help="Optional RNG seed.")

    p_sum = sub.add_parser("summarize", help="Summarize scored blinded trials.")
    p_sum.add_argument("scores", type=Path, help="Scores JSON array.")
    p_sum.add_argument("reveal", type=Path, help="Reveal mapping JSON.")

    args = parser.parse_args()
    if args.command == "lint":
        cmd_lint(args.target)
    elif args.command == "blind":
        cmd_blind(args.trials, args.out_dir, args.seed)
    elif args.command == "summarize":
        cmd_summarize(args.scores, args.reveal)


if __name__ == "__main__":
    main()
