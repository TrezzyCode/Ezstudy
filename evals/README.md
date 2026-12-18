# EzStudy evals

Test cases for the skill as a whole: does it pick the right route, cite real pages, avoid inventing content, keep cram output short, render its diagrams, and refuse graded work politely?

## Files

| Path | What it is |
|---|---|
| `evals.json` | The cases: `prompt`, input `files`, `expected_route`, `expected_output`, `expectations` (graded by reading), `must_avoid`, and `checks` (run by `check.py`) |
| `files/` | Inputs that only the evals use (e.g. a pasted live quiz). Course material lives in `tests/fixtures/`, all written for this project |
| `check.py` | Runs the mechanical checks against a run folder. Standard library only |
| `runs/<date>/<id>/` | One run: `response.md` (everything the user would see), `outputs/` (files the skill wrote), `grading.json` (expectations graded by reading) |
| `REPORT.md` | Pass rate, failures, fixes |

## Check types

| Type | Passes when |
|---|---|
| `pages_exist` | every `p.N` in the response exists in `outputs/extracted.json` |
| `no_pages` | no `p.N` at all (for inputs without material) |
| `contains_all` / `contains_any` / `contains_none` | the response contains all / any / none of `values` |
| `max_chars` | the response is at most `value` characters |
| `files_exist` | the listed files are in `outputs/` |
| `mermaid_renders` | every Mermaid block renders with mermaid-cli (SKIP when it is not installed) |
| `description_excludes` | the skill description's negative triggers mention `values` |

An eval passes when no check fails **and** `grading.json` grades every expectation in `evals.json` as passed.

## Running a round

1. For each case, give the prompt and files to Claude with the skill installed, and save the whole reply to `runs/<date>/<id>/response.md` and the files it wrote to `outputs/`.
2. Grade each expectation in `grading.json`:
   ```json
   {"run": "round 1", "grader": "who graded",
    "expectations": [{"text": "<same text as evals.json>", "passed": true, "evidence": "where in the response"}]}
   ```
3. Run the checks (install mermaid-cli or set `EZSTUDY_MMDC` so diagrams are checked, not skipped):
   ```bash
   python evals/check.py evals/runs/<date>
   python evals/check.py evals/runs/<date> --only os-cram-3h --json results.json
   ```
4. For each failure, fix the skill (or the eval, if the eval was wrong), note it in `REPORT.md`, and rerun that case.

`no-trigger-debug` only checks the description. Whether a model actually skips the skill is a triggering test: run the prompt in a client with the skill installed and confirm it does not load.
