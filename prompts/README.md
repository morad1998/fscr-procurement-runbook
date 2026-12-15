# Prompts used in the walkthrough

Paste these into your AI coding assistant with the FSCR repository open as the
working folder. Replace the text in angle brackets. The wording follows the
entry points FSCR's own `AGENTS.md` and `README.md` prescribe.

## 1. Orientation (no environment needed)

```text
Introduce me to FSCR and explain what I can do with it.
```

## 2. Start the Procurement project (local planning only)

```text
Help me start an Oracle Fusion Procurement implementation for <company>.
Scope: the full Procurement offering. Create the project locally and prepare
the task mapping. Do not create a Run Book yet.
```

## 3. Connect to the development environment

```text
Help me connect FSCR to my Fusion environment. I have not created the OAuth
client yet. Walk me through it one step at a time.
```

## 4. Readiness check (read-only)

```text
Use shared.validation.prevalidation to validate my configured Fusion
environment before setup. Pillar: SCM. Offering: Procurement. Reuse my current
FSCR project. Perform read-only readiness checks without creating or changing
any Run Book. Save JSON and HTML reports.
```

## 5. Create the Run Book

```text
Prevalidation is accepted. Create the Run Book for my Procurement project and
show me the dashboard.
```

## 6. Work one task (the pilot)

```text
Next Run Book task: Manage Procurement Agents. Generate the sample workbook,
then stop so I can fill it in.
```

```text
Here is the completed workbook: <path>. Validate it. Do not upload yet.
```

```text
I approve uploading the validated file exactly as shown, to <environment name>.
```

```text
Show me the status and any errors for that load.
```

## 7. Review the phase

```text
Review my Procurement project: which requirements and tasks are complete,
which have gaps, and who owns each gap?
```

```text
Generate the validation summary report from the saved evidence.
```

## 8. Resume in a later session

```text
Resume my implementation project and summarize where we left off.
```
