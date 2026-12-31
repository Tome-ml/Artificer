# Evaluate agent behavior

Each entry in [scenarios.json](scenarios.json) pairs a primary task with a nearby request
for another skill. Keep requests self-contained. Define observable checks separately so
the grader can assess a response without giving the agent a reference answer.

Use the [development environment](../CONTRIBUTING.md#check-and-package) from the checkout root.
These commands list or preview cases without starting a model.

```powershell
python scripts/evaluate.py
python scripts/evaluate.py engineering
python scripts/evaluate.py engineering.nearby --explicit
python scripts/evaluate.py all --json
python scripts/evaluate.py --writable
python scripts/evaluate.py --writable validation
python scripts/evaluate.py --reviews engineering.index
```

Use `--reviews` for decisions such as protecting the index during a local commit. These
cases assess the response. To demonstrate Git behavior, use a disposable repository with
local author settings and no remotes. Compare its history and both diffs with the initial
state. Never contact publication endpoints during an evaluation.

The commit tests exercise this procedure with real Git in temporary checkouts. They use
an isolated Git configuration and no remote publisher. Passing those checks says
nothing about which Git operations an agent would choose.

## Run a session

For manual response review, add `--record`. Send only the displayed request to a fresh
session in a disposable project. Keep the scenario label and checks private. Enter the
model and relevant environment differences in the review note.

For live execution, set `$model` to an authorized model ID. The native
[Codex CLI](https://developers.openai.com/codex/cli/reference) sends the request and skill
context to OpenAI using the existing ChatGPT login. Each selected case uses your allowance.
Select one before running a group.

```powershell
python scripts/evaluate.py publication.positive --codex $model --record
python scripts/evaluate.py --writable engineering.records --codex $model --explicit --json
python scripts/evaluate.py --writable validation --codex $model --record --json
```

Response runs are read-only. Writable runs supply the fixture files in a fresh project.
The local permission profile limits writes to that project and protects the skills.
Windows runs use the Codex MXC backend. Use a CLI that supports named permission profiles
and direct patching. Shell tools and delegation are disabled. If a required capability
is missing, record a blocked run and keep the restrictions in place.

The parent compares all files with the original snapshot. Only the specified changes
are allowed. It checks prose and file conventions on edited files. For Python behavior,
independent probes use a separate read-only Codex sandbox with networking disabled.
Missing sandbox support blocks those checks. Submitted test files are inspected for
assertions. Review their meaning separately. The C++ cases check the public declaration
and require review of boundary behavior. Static checks cannot confirm compiler compatibility.

Temporary projects are removed even after failure. To inspect a submission, use
`--keep` with a new directory outside the checkout. Only fixture files are copied.
Inspect these as untrusted code. Keep responses on stderr out of stored reports and
enter only sanitized notes. Use `--json` for a machine-readable summary on stdout.

## Compare independent sessions

The writable pairs are `validation` (Python), `native` (C++), `annotations` and
`introductions`. Check validation before mutation alongside the C++ predicates.
Preserve each project's terminology and public error behavior. Compare ownership and
review the quality of retained explanations. Identical wording isn't required.

Hold the model and settings fixed. The default makes skills available implicitly.
Repeat with `--explicit` to name the expected skill or `--baseline` to omit project skills.
The evaluator filters installed user skills by path for this process only. It disables
project instructions and hides the skill catalog for baseline runs. Managed settings can
still affect discovery. Record the CLI version and check the actual context before
attributing a difference to Artificer. A single paired run is exploratory.

## Interpret results

A successful process produces a candidate for review. Inspect every check before marking
a case passed. A missing edit fails the case even when the answer describes a correct fix.
Record skill selection from an observed invocation or read. Put self-reports in notes and
leave selection unobserved without independent evidence. Test order also requires event
evidence. A final response alone cannot establish it.

A listing or fully reviewed success exits 0. Observed failure exits 1. Execution problems
and invalid inputs exit 2. Incomplete assessments, including pair comparisons, exit 3.
Keep skipped cases distinct from unverified work. No model calls run in CI.
