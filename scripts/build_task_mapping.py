#!/usr/bin/env python3
"""Build the local planning inputs FSCR needs for one Fusion offering.

Reads only the catalogs shipped in an FSCR checkout. It makes no network calls.

Outputs (in --out):
  scope.json                    offering + functional areas in scope
  setup-task-sequence.json      every task occurrence, in catalog order
  identified-task-mapping.json  the file FSCR's project initializer requires

Ordering rule: functional areas in the catalog's own order, then tasks by their
catalog display sequence. FSCR ships a dependency graph for HCM only, so for
other pillars the catalog order is the only ordering source available.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

CATALOG = "knowledge/setup-task-catalog/effective/offering-functional-area-task-catalog.json"
PILLARS = "knowledge/setup-task-catalog/effective/pillars-offerings-mapping.json"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def display_sequence(task: dict) -> tuple[int, float]:
    try:
        return (0, float(task.get("displaySequence")))
    except (TypeError, ValueError):
        return (1, 0.0)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--fscr-root", required=True, help="Path to the FSCR checkout.")
    parser.add_argument("--offering", required=True, help='Offering name, for example "Procurement".')
    parser.add_argument("--objective", required=True, help="Plain-language implementation objective.")
    parser.add_argument("--out", required=True, help="Staging directory for the three output files.")
    parser.add_argument("--id-prefix", default="TASK", help="Prefix for mapping row IDs.")
    args = parser.parse_args()

    root = Path(args.fscr_root)
    catalog = load(root / CATALOG)
    wanted = args.offering.strip().casefold()
    matches = [o for o in catalog["offerings"].values() if o["offeringName"].casefold() == wanted]
    if len(matches) != 1:
        names = sorted(o["offeringName"] for o in catalog["offerings"].values())
        print(f"error: offering {args.offering!r} not found. Available: {', '.join(names)}", file=sys.stderr)
        return 1
    offering = matches[0]
    pillar = next(
        (i["pillar"] for i in load(root / PILLARS)["items"] if i["offeringShortName"] == offering["offeringShortName"]),
        "Common",
    )

    scope = {
        "objective": args.objective,
        "pillar": pillar,
        "offeringShortName": offering["offeringShortName"],
        "offeringName": offering["offeringName"],
        "functionalAreas": [],
    }
    sequence, rows = [], []
    for fa_code in offering["functionalAreaOrder"]:
        fa = offering["functionalAreas"][fa_code]
        scope["functionalAreas"].append(
            {"functionalAreaShortName": fa_code, "functionalAreaName": fa["functionalAreaName"], "taskCount": len(fa["tasks"])}
        )
        for task in sorted(fa["tasks"], key=display_sequence):  # stable sort keeps catalog order on ties
            n = len(sequence) + 1
            mandatory = bool(task.get("MandatoryFlag"))
            sequence.append(
                {
                    "sequence": n,
                    "task_code": task["taskShortName"],
                    "task_name": task["taskName"],
                    "task_list_item_id": task.get("taskListItemShortName"),
                    "offering": offering["offeringName"],
                    "functional_area": fa["functionalAreaName"],
                    "functional_area_code": fa_code,
                    "catalog_display_sequence": task.get("displaySequence"),
                    "mandatory": mandatory,
                    "csv_export_import_supported": bool(task.get("csvExportImportSupportedFlag")),
                    "sequence_source": "catalog",
                    "depends_on": [],
                }
            )
            rows.append(
                {
                    "ID": f"{args.id_prefix}-{n:04d}",
                    "Phase": "Mandatory" if mandatory else "Optional",
                    "Oracle Setup Task / Activity": task["taskName"],
                    "Source Task Name": task["taskName"],
                    "Evidence": "Full offering scope selected from the FSCR effective catalog.",
                    "Data Paths": [],
                    "Notes": "",
                    "Pillar": pillar,
                    "Offering": offering["offeringName"],
                    "Functional Area": fa["functionalAreaName"],
                    "Resolver Sequence": n,
                    "Resolver Task List Item ID": task.get("taskListItemShortName"),
                    "Source Reference": "effective catalog",
                }
            )

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    diagnostics = []
    if pillar != "HCM":
        diagnostics.append(
            {"type": "graph_diagnostic", "message": f"No dependency graph for pillar {pillar}; order is catalog order and depends_on is empty."}
        )
    for name, payload in (
        ("scope.json", scope),
        ("setup-task-sequence.json", {"setup_task_sequence": sequence, "diagnostics": diagnostics, "source": catalog.get("catalogName")}),
        ("identified-task-mapping.json", {"tasks": rows}),
    ):
        (out / name).write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    unique = len({t["task_code"] for t in sequence})
    print(f"{offering['offeringName']} ({pillar}): {len(scope['functionalAreas'])} functional areas, "
          f"{len(sequence)} task occurrences, {unique} unique tasks, {sum(t['mandatory'] for t in sequence)} mandatory.")
    print(f"Wrote scope.json, setup-task-sequence.json, identified-task-mapping.json to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
