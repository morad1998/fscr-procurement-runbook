# Pilot task: Manage Procurement Agents

One task, start to finish. Use it to measure how long a task really takes in
your environment before you commit to a schedule.

| Item | Value |
|---|---|
| Task | Manage Procurement Agents |
| Task code | `PO_MANAGE_PROCUREMENT_AGENTS` |
| Functional area | Procurement Foundation |
| Mandatory | Yes |
| FSCR skill | `pillars/scm/procurement/procurement-foundation/manage-procurement-agents/` |
| Load route | Data Loader, REST, business object `procurementAgents` |

## What you must decide before you start

A procurement agent is a person allowed to work on purchasing documents for one
procurement business unit. For each agent, decide:

1. **Who**: the person, by display name. They must already exist as a user.
2. **Where**: the procurement business unit, by display name.
3. **Status**: Active or Inactive.
4. **What they may manage**: each document type is a separate yes/no flag.
5. **How much they may see of other agents' documents**: None, View, Modify or
   Full, per document type.

FSCR's rules for this task apply least privilege. If you leave a capability
blank it defaults to *not allowed*, and an access level left blank defaults to
*None*. A capability that is switched off must not keep an access level above
None. You supply names, not internal IDs: the loader resolves them.

## Example input (fictional)

| Agent | Procurement BU | Status | Manage purchase orders | Access to others' purchase orders | Manage requisitions | Access to others' requisitions |
|---|---|---|---|---|---|---|
| Sara Haddad | Example Trading BU | Active | Yes | Full | Yes | View |
| Omar Nasser | Example Trading BU | Active | Yes | None | No | None |

These are business fields, not workbook column headers. The real headers come
from the sample workbook that FSCR generates from your environment's metadata
in step 1 below. Copy your decisions into that workbook.

## Steps

Run from the FSCR repository root. Steps 1 to 4 need a signed-in session (see
the main article, step 6).

1. **Generate the sample workbook.** Read-only: it fetches metadata and loads
   nothing.

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "procurementAgents" \
     --output-dir "project/procurement-demo/artifacts/pillars/scm/procurement/procurement-foundation/manage-procurement-agents"
   ```

   Keep the three generated workbooks together: the editable sample, the
   attribute details, and the key fields.

2. **Fill in the editable sample** with your agents.

3. **Validate.** Run from `core/data-loader`. Nothing is uploaded.

   ```bash
   python3 scripts/validate_data_load_file.py <path-to-your-workbook>
   ```

4. **Request the upload, review, then approve.** The first command stops and
   shows you exactly what would be sent. Only a separate, explicit approval of
   that same file lets the load start. In practice you do this through the
   assistant (see `prompts/README.md`), which runs the approval step for you.

   ```bash
   python3 scripts/upload_and_initiate.py <path-to-your-workbook> \
     --preflight-envelope-output <internal-envelope-path>
   ```

5. **Check the result.** An accepted submission is not a finished load.

   ```bash
   python3 scripts/get_data_load_info.py <request-id>
   ```

6. **Confirm in Fusion.** Open Setup and Maintenance, find the task, and check
   that both agents appear with the access you intended.

## What to record

| Measure | Your result |
|---|---|
| Time to decide the inputs | |
| Time from sample to validated file | |
| Validation errors on first attempt | |
| Time from approval to confirmed load | |
| Anything you had to fix by hand in Fusion | |

Multiply by the number of loader-routed tasks in your scope for a first,
honest schedule estimate.
