# Implementing Oracle Fusion Procurement with FSCR: a step-by-step run book

A worked example of planning and configuring the Oracle Fusion Cloud
**Procurement** offering with Oracle's open-source
[Fusion Setup and Configuration Registry (FSCR)](https://github.com/oracle/Fusion-Setup-Configuration-Registry),
with the scripts and the generated run book so you can repeat it.

> **What was and was not executed.** Steps 1 to 3 (local planning) were run for
> real against the FSCR repository, and every number in this article comes
> from that run. Steps 5 to 12 need a Fusion environment and **were not
> executed**: they describe the procedure FSCR's own skills prescribe, using
> the commands those skills document. Treat them as a procedure to test in a
> development environment, not as a record of results.
>
> This is an independent community write-up. It is not an Oracle publication
> and is not endorsed by Oracle. FSCR itself is sample and reference material,
> not a supported Fusion product feature.

## What is in this repository

| Path | What it is |
|---|---|
| [`runbook/procurement-runbook.md`](runbook/procurement-runbook.md) | The run book: 577 task rows in six phases, with how each task is done |
| [`runbook/procurement-runbook.csv`](runbook/procurement-runbook.csv) | The same rows for a spreadsheet or tracker |
| [`runbook/phases.json`](runbook/phases.json) | The phase grouping. Edit it to fit your project |
| [`scripts/plan_locally.py`](scripts/plan_locally.py) | One command that runs the whole local planning stage |
| [`scripts/build_task_mapping.py`](scripts/build_task_mapping.py) | Builds scope, task order and task mapping from the FSCR catalog |
| [`scripts/runbook_report.py`](scripts/runbook_report.py) | Turns an FSCR project into the phased run book |
| [`examples/procurement-agents-pilot.md`](examples/procurement-agents-pilot.md) | One task worked from start to finish |
| [`prompts/README.md`](prompts/README.md) | The prompts to give your AI assistant at each step |

The scripts read local files only. They never contact Fusion.

## The case

**Example Trading Company** (fictional) is implementing Fusion Procurement in a
development environment. The scope is the whole Procurement offering as FSCR's
catalog defines it. There is no existing configuration to migrate.

## The result in one table

| Measure | Value |
|---|---|
| Functional areas in the offering | 30 |
| Task rows in catalog order | 577 |
| Unique tasks (many repeat across functional areas) | 404 |
| Unique tasks the catalog marks mandatory | 75 |
| Unique tasks with an FSCR task skill | 152 (38%) |
| Unique tasks with a guidance file only | 48 (12%) |
| Unique tasks with no FSCR content | 204 (50%) |
| Mandatory tasks without a task skill | 31 |

Half of the offering has no FSCR content. FSCR speeds up the half it covers and
gives you a single ordered list for the rest. It does not configure
Procurement on its own.

How the 152 covered tasks are loaded:

| Route | Tasks |
|---|---|
| Data Loader, FSM CSV import | 82 |
| Data Loader, REST | 49 |
| Data Loader, FBDI | 4 |
| CX import | 2 |
| Task skill with no loader route declared | 15 |

## Before you start

- **FSCR requirements** (from its README at the time of writing): Fusion
  release 26D or later with the November 6, 2026 maintenance pack for
  non-Payroll skills. Check the current README, because this moves.
- **Python** 3.11 or 3.12.
- **An AI coding assistant** that can open a folder and run commands. Oracle
  states it tested FSCR with one specific model. Test with the one you will use.
- **A development environment.** FSCR does not tell development from
  production and has no rollback.

Commands below use `python3`. On Windows use `python`.

## Part A: plan locally (no environment needed)

### Step 1. Get FSCR and this repository

```bash
git clone https://github.com/oracle/Fusion-Setup-Configuration-Registry.git
git clone https://github.com/morad1998/fscr-procurement-runbook.git
```

**Windows:** FSCR contains paths longer than 260 characters. Extracting the ZIP
download with Explorer or `Expand-Archive` failed in this walkthrough. Clone
into a short path such as `C:\fscr` and enable long paths first:

```bash
git config --global core.longpaths true
```

### Step 2. Run the planning stage

```bash
python3 fscr-procurement-runbook/scripts/plan_locally.py \
  --fscr-root Fusion-Setup-Configuration-Registry \
  --customer "Example Trading Company" \
  --objective "Implement Oracle Fusion Cloud Procurement for Example Trading Company" \
  --project-id procurement-demo
```

This took about four minutes on a laptop. It does five things:

1. **Builds the scope and task order.** It reads FSCR's catalog, lists the 30
   functional areas of Procurement, and orders every task: functional areas in
   catalog order, then tasks by their catalog sequence.
2. **Creates the FSCR project.** It calls FSCR's own
   `initialize_project_workspace.py` with `--no-create-runbook`, so nothing is
   created in Oracle. FSCR checks each task name against its catalog. All 577
   matched exactly.
3. **Saves the scope and order** inside the project, where FSCR expects them.
4. **Generates FSCR's planning files.** It calls FSCR's
   `create_project_runbook.py --refresh-artifacts`, which matches each task to
   its skill and writes `setup-task-plan.json`, `task-context.json` and
   `runbook-plan.json`. The project state becomes
   `runbook_control.status: pending`.
5. **Writes the run book** in this repository's `runbook/` folder.

The project lives in `Fusion-Setup-Configuration-Registry/project/procurement-demo/`.
FSCR's `.gitignore` keeps it out of version control. That folder is the
project's memory: every later session resumes from it, not from chat history.

To plan a different offering, pass `--offering` and your own `--phases` file.

### Step 3. Read the run book

Open [`runbook/procurement-runbook.md`](runbook/procurement-runbook.md). The
six phases follow the catalog order, grouped so that each phase ends in
something you can test:

| Phase | Functional areas | Unique tasks | Mandatory | With task skill | Exit test |
|---|---|---|---|---|---|
| 1. Enterprise foundation | 7 | 75 | 30 | 42 | A test user signs in and sees the procurement business unit |
| 2. Procurement core | 7 | 111 | 13 | 62 | A buyer creates a purchase order and it is approved |
| 3. Requisition to receipt | 4 | 31 | 6 | 9 | A requisition becomes an order and the goods are received |
| 4. Invoice to pay | 4 | 96 | 10 | 26 | An invoice is matched, taxed, approved and paid |
| 5. Strategic procurement (optional) | 6 | 54 | 9 | 12 | A negotiation is published, answered and awarded |
| 6. Extensions (optional) | 2 | 37 | 7 | 1 | Deployed flexfields appear on purchasing pages |

Three things to look for:

- **Repeat.** A task listed again under a later functional area. Do it once.
  173 of the 577 rows are repeats.
- **Review.** FSCR found several candidate skills for the task and picked one
  by path order. Check that the choice fits. There are 16.
- **Phase 4 is the weak spot.** 70 of its 96 tasks have no FSCR content.
  Payables, payments, cash management and tax are mostly manual here.

The phases and exit tests are this article's suggestion, not part of FSCR. The
task order inside them is FSCR's catalog order.

### Step 4. Make the design decisions first

FSCR orders tasks. It does not make these decisions, and several cannot be
changed once created. Settle them, in writing, before Phase 1:

- Legal entities, ledgers and chart of accounts
- Business units, and which ones perform procurement and requisitioning
- Purchasing category hierarchy
- Who the buyers are and what each may access
- Approval rules and limits
- Tax regime and payment terms

Save the decisions in the project's `decisions/` folder so later sessions can
read them.

## Part B: configure in the development environment (not executed here)

### Step 5. Prepare the environment

An administrator does these once:

1. Set the profile option `ORA_HRC_DL_ENABLE_FSCR` to `Y`.
2. Give the FSCR user the Run Book duties
   `ORA_PER_RUN_BOOK_TEMPLATE_BUILDER_DUTY`,
   `ORA_PER_RUN_BOOK_EXPLORATION_DUTY` and `ORA_PER_MY_RUN_BOOKS_ACCESS_DUTY`,
   the Human Capital Management Integration Specialist role for Data Loader,
   and `SETUP_FUNCTIONALSETUPMANAGER_IMPORT_RWD` for FSM imports.
3. In the environment's Identity Domain, create a public OAuth client of type
   **Mobile Application**: authorization code grant, callback
   `http://127.0.0.1:8765/oauth/callback`, the resource scopes FSCR needs, then
   activate it and copy the OAuth Client ID.
4. Fill in `core/auth/fusionEnv.properties`: `environment`, `restBaseUrl`,
   `clientId`, and the four mandatory scopes `scope`, `ai_scope`, `boss_scope`
   and `fusion_common_scope`. Copy each scope exactly as the client shows it.

FSCR's onboarding skill walks through this with screenshots. Ask your
assistant: *"Help me connect FSCR to my Fusion environment."* Never put a
password, secret or token in any repository file.

### Step 6. Enrol the environment and sign in

From the FSCR root:

```bash
python3 core/auth/fusion-oauth-authentication/scripts/fusion_auth_setup.py trust \
  --fusion-url https://<your-fusion-host> --environment <environment-name> \
  --client-id <oauth-client-id>

python3 core/auth/fusion-oauth-authentication/scripts/fusion_login.py --token-cache auto
```

The first command records which environment you trust, in a private file
outside the repository. The second opens a browser sign-in and caches a token,
also outside the repository.

### Step 7. Run the readiness check

Ask the assistant (full prompt in [`prompts/README.md`](prompts/README.md)) to
run `shared.validation.prevalidation` for SCM, Procurement. It is read-only and
checks five things: sign-in and release, the project scope, whether the
offering and its features are actually opted in, whether the Data Loader
interface answers, and whether Run Books can be read.

The verdict is `READY`, `READY WITH WARNINGS` or `NOT READY`, saved as JSON and
HTML in the project. FSCR will not create a Run Book until you accept the
result or explicitly choose to skip. Saying nothing is not a skip.

### Step 8. Create the Run Book

Once readiness is accepted, the assistant creates the Run Book in Fusion from
`runbook-plan.json` and shows its dashboard. Under the hood it runs, from
`core/runbook`:

```bash
python3 scripts/runbook_rest.py create-runbook --project-root <absolute-project-path>
```

The request is sent once and never retried. On success the project state
changes from `pending` to `active`. No data load is allowed before that.

### Step 9. Run one pilot task

Before working through phases, do one task end to end and time it. Use
[`examples/procurement-agents-pilot.md`](examples/procurement-agents-pilot.md):
*Manage Procurement Agents*, sequence 130, mandatory, loaded through Data
Loader REST as `procurementAgents`.

The pilot shows the loop every loader-routed task follows:

1. **Sample.** Generate the workbook from your environment's metadata.
2. **Fill.** Enter your values.
3. **Validate.** Check the file locally. Nothing is uploaded.
4. **Approve.** You approve the exact validated file. Asking to "load the
   data" only triggers validation. The upload needs a separate approval.
5. **Load.** The file goes through Data Loader, the only permitted import
   route.
6. **Check.** Ask for status and errors. An accepted submission is not a
   finished load.

### Step 10. Work the phases

For each phase, in order:

1. Take the next task from the run book.
2. If it has a loader route, follow the pilot loop.
3. If it is guidance-only or manual, configure it in Setup and Maintenance and
   mark it complete in the Run Book yourself.
4. Skip rows marked *Repeat*.
5. When the phase's tasks are done, run its exit test.
6. Export the phase's setup data as a baseline before starting the next phase.
   There is no rollback, so this is your only reference point.

### Step 11. Validate and report

FSCR separates three requests. Ask for the one you mean:

| You want | FSCR skill | What it does |
|---|---|---|
| Is the setup complete? | `configuration-completeness-validator` | Compares approved requirements with what was done, lists gaps and owners. Read-only |
| Does it work? | `transactional-validation-coordinator` | Runs one test transaction per request |
| A report | `implementation-summary-and-evidence` | Builds HTML from saved evidence. Runs no checks |

A report reflects saved evidence. It does not refresh live status.

### Step 12. Resume later

Open the FSCR folder again and ask: *"Resume my implementation project and
summarize where we left off."* The assistant reads
`project/procurement-demo/state/project-state.json`.

## A first effort estimate

This is an estimate from a formula, not a measurement. Replace it with your
pilot's numbers.

**Assumptions:** two functional consultants and one technical consultant,
about 90 productive hours a week between them. In scope are all mandatory
tasks plus 30% of the optional ones, about 174 tasks. Each task takes 2 hours
with a task skill, 3 with guidance only, 4 with no content.

| Phase | Tasks in scope | Hours | Weeks |
|---|---|---|---|
| 1. Enterprise foundation | 43 | 108 | 1.2 |
| 2. Procurement core | 42 | 114 | 1.3 |
| 3. Requisition to receipt | 14 | 40 | 0.4 |
| 4. Invoice to pay | 36 | 122 | 1.4 |
| 5. Strategic procurement | 23 | 78 | 0.9 |
| 6. Extensions | 16 | 61 | 0.7 |
| **Total** | **174** | **523** | **5.8** |

Add one to two weeks for environment readiness and one to two for end-to-end
testing: **8 to 10 weeks** for the full offering, **6 to 8 weeks** for phases 1
to 4 only. Not included: data migration, integrations, reports, user
acceptance testing and training.

## What FSCR does not do for you

- **No dependency order for SCM.** FSCR ships a dependency graph for HCM only.
  The order here is catalog order. If a task fails because a prerequisite is
  missing, record the dependency in your project's decisions.
- **No design decisions.** See step 4.
- **No coverage for half the tasks.** See the first table.
- **No environment safety net.** It does not distinguish production from
  development and cannot undo a load.
- **No finished-load guarantee.** Always ask for status and errors.

## Adapting this to your project

- **Smaller scope:** delete the phases you do not need from
  `runbook/phases.json`. Every functional area in the project must appear in a
  phase, so narrow the task mapping too, or keep the unused areas in a final
  "out of scope" phase.
- **Another offering:** `--offering "Order Management"` with a matching phases
  file. Use the functional-area codes from `scope.json`.
- **Your tracker:** import `runbook/procurement-runbook.csv`.

## Licence and attribution

Released under the Universal Permissive License 1.0. See
[`LICENSE.txt`](LICENSE.txt) and [`NOTICE.txt`](NOTICE.txt).

The task names, task codes and functional-area names in `runbook/` are derived
from FSCR's setup-task catalog, Copyright (c) 2026 Oracle and/or its
affiliates, released under the same licence. Oracle and Oracle Fusion are
trademarks of Oracle. Report FSCR defects to the FSCR repository and Fusion
product issues to Oracle Support.
