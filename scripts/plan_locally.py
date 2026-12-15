#!/usr/bin/env python3
"""Run the whole local planning stage in one command.

Steps, all offline:
  1. build_task_mapping.py        scope, ordered sequence, task mapping
  2. FSCR initialize_project_workspace.py --no-create-runbook
  3. copy scope and sequence into the new project
  4. FSCR create_project_runbook.py --refresh-artifacts   (slow: it rescans
     every skill for every task, so allow several minutes)
  5. runbook_report.py            phased run book in Markdown and CSV

It never contacts Fusion and never creates an Oracle Run Book. It refuses to
reuse an existing project folder.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
INITIALIZER = "core/project-mgmt/project-workspace-initializer/scripts"


def run(command: list[str], cwd: Path | None = None) -> None:
    print("\n$ " + " ".join(command), flush=True)
    subprocess.run(command, cwd=cwd, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--fscr-root", required=True, help="Path to the FSCR checkout.")
    parser.add_argument("--offering", default="Procurement")
    parser.add_argument("--pillar", default="SCM", choices=["CX", "Common", "ERP", "HCM", "SCM"])
    parser.add_argument("--customer", required=True)
    parser.add_argument("--objective", required=True)
    parser.add_argument("--project-id", required=True, help="Lowercase, hyphenated folder name under project/.")
    parser.add_argument("--phases", default=str(HERE.parent / "runbook" / "phases.json"))
    parser.add_argument("--out", default=str(HERE.parent / "runbook"))
    parser.add_argument("--name", default="procurement")
    args = parser.parse_args()

    root = Path(args.fscr_root).resolve()
    project = root / "project" / args.project_id
    if project.exists():
        print(f"error: {project} already exists. Choose another --project-id.", file=sys.stderr)
        return 1

    py = sys.executable
    with tempfile.TemporaryDirectory() as stage:
        run([py, str(HERE / "build_task_mapping.py"), "--fscr-root", str(root), "--offering", args.offering,
             "--objective", args.objective, "--out", stage])
        run([py, f"{INITIALIZER}/initialize_project_workspace.py", "--project-id", args.project_id,
             "--customer", args.customer, "--implementation-objective", args.objective,
             "--pillar", args.pillar, "--offering", args.offering,
             "--identified-task-mapping", str(Path(stage) / "identified-task-mapping.json"),
             "--no-create-runbook"], cwd=root)
        for name, target in (
            ("scope.json", "artifacts/router/project-objective-classifier/current"),
            ("setup-task-sequence.json", "artifacts/shared/implementation-planning/task-dependency-resolver/current"),
        ):
            (project / target).mkdir(parents=True, exist_ok=True)
            shutil.copy2(Path(stage) / name, project / target / name)
    run([py, f"{INITIALIZER}/create_project_runbook.py", "--project-root", f"project/{args.project_id}",
         "--refresh-artifacts"], cwd=root)
    run([py, str(HERE / "runbook_report.py"), "--fscr-root", str(root), "--project-id", args.project_id,
         "--phases", args.phases, "--out", args.out, "--name", args.name])
    print(f"\nDone. Project: {project}\nRun book:  {Path(args.out) / (args.name + '-runbook.md')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
