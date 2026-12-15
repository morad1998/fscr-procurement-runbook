#!/usr/bin/env python3
"""Turn an initialized FSCR project into a readable, phased run book.

Reads the planning artifacts FSCR wrote under project/<id>/ and the skill
manifests in the FSCR checkout. It makes no network calls and changes nothing
inside the FSCR checkout.

Outputs (in --out):
  <name>-runbook.md    phased run book, one table per functional area
  <name>-runbook.csv   the same rows, flat, for spreadsheets
  <name>-summary.json  the counts used in the article
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import re
import sys
from pathlib import Path

PLAN = "artifacts/shared/runbook/current/setup-task-plan.json"
SEQUENCE = "artifacts/shared/implementation-planning/task-dependency-resolver/current/setup-task-sequence.json"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def manifest_field(text: str, field: str) -> str | None:
    match = re.search(rf"{re.escape(field)}:\s*[\"'`]?([A-Za-z0-9_]+)", text)
    return match.group(1) if match else None


def route_for(root: Path, task: dict, cache: dict) -> tuple[str, str]:
    """Return (coverage, route) for one planned task."""
    path = task.get("skill_path")
    if not path:
        return "none", "Manual in Fusion (no FSCR content)"
    if not path.endswith("/SKILL.md"):
        return "guidance", "Manual, with FSCR guidance file"
    if path not in cache:
        text = (root / path).read_text(encoding="utf-8")
        cache[path] = (manifest_field(text, "dataloader_import_mode"), manifest_field(text, "businessObject"))
    mode, business_object = cache[path]
    labels = {
        "REST": "Data Loader, REST",
        "FSM": "Data Loader, FSM CSV import",
        "FBDI": "Data Loader, FBDI",
        "HDL": "Data Loader, HDL",
        "ESS": "Scheduled process (ESS)",
        "CXIMPORT": "CX import",
    }
    route = labels.get(mode or "", "Task skill, no loader route declared")
    if business_object and mode in {"REST", "HDL"}:
        route += f" (`{business_object}`)"
    return "skill", route


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--fscr-root", required=True)
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--phases", required=True, help="JSON file grouping functional-area codes into phases.")
    parser.add_argument("--out", required=True)
    parser.add_argument("--name", default="procurement")
    args = parser.parse_args()

    root = Path(args.fscr_root)
    project = root / "project" / args.project_id
    plan = load(project / PLAN)["tasks"]
    sequence = {t["sequence"]: t for t in load(project / SEQUENCE)["setup_task_sequence"]}
    phases = load(Path(args.phases))["phases"]
    phase_of = {code: p for p in phases for code in p["functional_areas"]}

    rows, seen, cache = [], set(), {}
    for task in sorted(plan, key=lambda t: t["sequence"]):
        meta = sequence[task["sequence"]]
        if meta["task_name"] != task["task_name"]:
            print(f"error: plan and sequence disagree at {task['sequence']}", file=sys.stderr)
            return 1
        phase = phase_of.get(meta["functional_area_code"])
        if phase is None:
            print(f"error: functional area {meta['functional_area_code']} is not in any phase", file=sys.stderr)
            return 1
        coverage, route = route_for(root, task, cache)
        code = task.get("task_code") or meta["task_code"]
        repeat = code in seen
        seen.add(code)
        selection = (task.get("skill_selection") or {}).get("selected_by")
        rows.append(
            {
                "phase": phase["id"],
                "phase_name": phase["name"],
                "sequence": task["sequence"],
                "functional_area": meta["functional_area"],
                "task": task["task_name"],
                "task_code": code,
                "mandatory": meta["mandatory"],
                "csv_supported": meta["csv_export_import_supported"],
                "repeat": repeat,
                "coverage": coverage,
                "route": route,
                "review_skill_choice": selection == "LEXICOGRAPHIC_PATH",
                "skill_path": task.get("skill_path") or "",
            }
        )

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    with (out / f"{args.name}-runbook.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    # A task counts as mandatory if the catalog marks any of its occurrences mandatory.
    mandatory_codes = {r["task_code"] for r in rows if r["mandatory"]}

    def count(items: list[dict]) -> dict:
        first = [r for r in items if not r["repeat"]]
        by = collections.Counter(r["coverage"] for r in first)
        return {
            "occurrences": len(items),
            "unique": len(first),
            "mandatory": sum(r["task_code"] in mandatory_codes for r in first),
            "skill": by["skill"],
            "guidance": by["guidance"],
            "none": by["none"],
            "mandatory_without_skill": sum(r["task_code"] in mandatory_codes and r["coverage"] != "skill" for r in first),
            "review_skill_choice": sum(r["review_skill_choice"] for r in first),
        }

    summary = {"total": count(rows), "phases": []}
    routes = collections.Counter(re.sub(r" \(`.*", "", r["route"]) for r in rows if not r["repeat"])
    summary["routes"] = dict(routes.most_common())
    lines = [
        f"# {args.name.title()} run book",
        "",
        "Generated by `scripts/runbook_report.py` from an FSCR project's local planning files.",
        "Nothing here was executed against a Fusion environment.",
        "",
        "**How to read it.** M = mandatory in the catalog, O = optional. "
        "*Repeat* marks a task already listed earlier under another functional area: do it once. "
        "*Review* marks a task where FSCR found several candidate skills and picked one by path order: check the choice.",
        "",
        "## Summary",
        "",
        "| Phase | Functional areas | Unique tasks | Mandatory | With task skill | Guidance only | No content |",
        "|---|---|---|---|---|---|---|",
    ]
    for phase in phases:
        items = [r for r in rows if r["phase"] == phase["id"]]
        c = count(items)
        summary["phases"].append({"id": phase["id"], "name": phase["name"], "functional_areas": len(phase["functional_areas"]), **c})
        lines.append(
            f"| {phase['id']}. {phase['name']} | {len(phase['functional_areas'])} | {c['unique']} | {c['mandatory']} | {c['skill']} | {c['guidance']} | {c['none']} |"
        )
    t = summary["total"]
    lines.append(f"| **Total** | {sum(len(p['functional_areas']) for p in phases)} | **{t['unique']}** | **{t['mandatory']}** | **{t['skill']}** | **{t['guidance']}** | **{t['none']}** |")
    for phase in phases:
        lines += ["", f"## Phase {phase['id']}: {phase['name']}", "", f"**Exit test:** {phase['exit_test']}"]
        items = [r for r in rows if r["phase"] == phase["id"]]
        for area in dict.fromkeys(r["functional_area"] for r in items):
            lines += ["", f"### {area}", "", "| Seq | Task | Task code | M/O | How it is done | Notes |", "|---|---|---|---|---|---|"]
            for r in (x for x in items if x["functional_area"] == area):
                notes = ", ".join(n for n, on in (("Repeat", r["repeat"]), ("Review", r["review_skill_choice"])) if on)
                lines.append(f"| {r['sequence']} | {r['task']} | `{r['task_code']}` | {'M' if r['mandatory'] else 'O'} | {r['route']} | {notes} |")
    (out / f"{args.name}-runbook.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / f"{args.name}-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
