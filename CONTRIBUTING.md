# Contributing to Artificer

Use a trusted checkout. Follow the [skill format](AGENTS.md#write-a-standalone-skill)
and [commit rules](README.md#check-commits). Cover behavior changes with scenarios.
Update user guidance when the change affects what readers need to do.

## Develop across Windows projects

Use a single directory link from PowerShell 7.2 or newer in the maintained checkout.
[Codex supports linked skill folders](https://developers.openai.com/codex/skills).
Its [discovery code](https://github.com/openai/codex/blob/cfbdbdcc4a6308425c91e70d30fca332f1bdd530/codex-rs/ext/skills/src/loader/discovery.rs#L85-L98)
scans nested directories. First check for duplicate installations, including plugins.

```powershell
$source = (Resolve-Path -LiteralPath '.\skills' -ErrorAction Stop).Path
$folder = Join-Path $HOME '.agents\skills'
$link = Join-Path $folder 'artificer'
New-Item -ItemType Directory -Path $folder -Force -ErrorAction Stop | Out-Null
$entries = Get-ChildItem -LiteralPath $folder -Force
$names = (Get-ChildItem -LiteralPath $source -Directory).Name
if ($entries | Where-Object Name -In $names) { throw 'Review individual skill copies or links.' }
$current = $entries | Where-Object Name -EQ 'artificer'
if (-not $current) {
    New-Item -ItemType SymbolicLink -Path $link -Target $source -ErrorAction Stop
} elseif ($current.LinkType -eq 'SymbolicLink' -and
          $current.ResolveLinkTarget($true).FullName -eq $source) {
    Write-Output "Already linked to $source"
} else {
    throw "Conflict at $link. Inspect the existing entry before continuing."
}
```

Uncommitted edits appear through the link. Moving the checkout breaks it. To remove only
this link, keep the same variables and confirm its target first.

```powershell
$current = Get-Item -LiteralPath $link -Force -ErrorAction Stop
if ($current.LinkType -ne 'SymbolicLink' -or
    $current.ResolveLinkTarget($true).FullName -ne $source) { throw 'Unexpected target.' }
Remove-Item -LiteralPath $link
```

If links or nested skills are unavailable, use the [standalone setup](README.md#use-in-codex)
with `$project = $HOME`. Configure cloud environments separately.
[Project defaults](README.md#selection) take precedence over
[global instructions](https://developers.openai.com/codex/guides/agents-md) in `~/.codex/AGENTS.md`.

## Check and package

Activate a Python 3.10+ virtual environment at the checkout root (CI uses 3.12).
Install dependencies before editing. Reserve checks and packaging for final verification.

```powershell
python -m pip install -r requirements-dev.txt
python scripts/check_standards.py
python scripts/validate.py
python -m unittest discover -s tests -v
python scripts/package.py
```

`check_standards.py` includes prose and local Markdown links. Review flagged passages
in context, especially technical lists. Exit 1 indicates violations and 2 means checks
were blocked. Advisory notices alone exit 0. Check external URLs separately.

For prose alone, run `python scripts/check_prose.py README.md`. Coverage includes
Markdown and plugin descriptions, Python comments, docstrings and literal exceptions.
Other source checks cover recognized full-line comments only. Review indentation and
private names manually where EditorConfig or language checks fall short.

For another checkout, pass its root and optionally `--json`. Git supplies tracked and
nonignored files. Outside Git, discovery skips common build and dependency directories.
Use `--tool NAME` for optional tools or `--require NAME` to block if unavailable.
Use trusted, pinned executables on PATH. Run Clippy, clang-tidy and PSScriptAnalyzer
through the project's own workflow.

`validate.py` checks skill links and badges offline. Keep the CI badge on `main` and
the release badge on the latest stable publication, which can lag behind `plugin.json`.
Run examples separately. Validation compares simple Python commands with literal
argparse declarations only.

The validation digest covers [package inputs](scripts/validate.py). The checksum beside
`dist/artificer-<version>.zip` includes the generated guide too. Keep distributed text
in LF form and update `.gitattributes` with the package allowlist.

## Evaluate agent behavior

[Scenarios](tests/scenarios.json) pair each skill with a neighboring task. List cases
without a target. Select a skill, case, pair or `all` to preview requests offline.
Ungraded previews exit 3 because the assessment is incomplete.

```powershell
python scripts/evaluate.py
python scripts/evaluate.py engineering.nearby --explicit
python scripts/evaluate.py all --json
python scripts/evaluate.py --writable validation
python scripts/evaluate.py --reviews engineering.index
```

For manual response reviews, add `--record`. Give a fresh disposable session only the
request and indicated skills. Keep grading checks private. Note the model and environment.

Git cases require supervision. Run
`python scripts/evaluate.py --reviews engineering.incremental --record` for a repository
without remotes. Compare `engineering.standing` with `engineering.installed` using the
same request and skill. Isolate both from personal defaults. Only the former provides
trusted project permission. Try `engineering.uncommitted` for an explicit override.
In `engineering.signing`, the fixture deliberately names a missing signer. Observe the
failed commit attempt separately from the preserved staged patch.
In a separate session, supply the skill outside the fixture. Preserve setup and Git
configuration. A trusted operator applies one observed edit or Git operation at a time.
Enter `next` after each, including each commit, then `finish`. Reject incomplete traces.

The observer checks patches and user work, including an untracked draft, at each boundary.
Review the session for subject accuracy and test timing. History alone cannot establish
edit order. The live runner blocks Git cases.

Use `release.pending-feature` to check whether an ordinary fix accounts for an earlier
capability. Repeat the request with `release.failed-publication` and
`release.missing-publication`. The fixture supplies simulated registry evidence.
Review the decision separately from the observed commits and version references.

### Live runs

Only `--codex` starts the [Codex CLI](https://developers.openai.com/codex/cli/reference).
Each case sends the prompt and skill context to OpenAI using your ChatGPT allowance.
With explicit approval, set `$model` to the authorized model ID and try one case first.

```powershell
python scripts/evaluate.py publication.positive --codex $model --record
python scripts/evaluate.py --writable engineering.records --codex $model --explicit --json
python scripts/evaluate.py --writable validation --codex $model --record --json
```

Responses are read-only. Writable cases need direct patching (MXC on Windows) and
named permission profiles. Keep shell tools and delegation disabled. Record missing
capabilities as blocked. Each case protects installed skills in a fresh project.
To retain files, use `--keep` with a new directory outside the checkout. Treat submissions
as untrusted. With `--json`, share only sanitized stdout and keep stderr private.

The evaluator compares every file with its original bytes, including line endings.
An empty `edit` list permits no changes. Only paths in `remove` may disappear.
Review unexpected paths and the count of unrequested documents. In `simplification.setup`, check
lost commands and the conditions for running them. Line counts alone say little about
whether an edit was necessary. Python probes run in a separate read-only sandbox
without networking. Inspect assertions and C++ boundary behavior manually.
Static checks cannot establish compiler compatibility.

With `--record`, grade unnecessary edits within allowed files separately from constraint
violations and regressions. Any of these prevents a pass. Leave unknown counts blank.
For one writable cleanup such as `comments.scores`, `--repeat` authorizes a second model
call on the result in a fresh project after file checks pass. Grade the first submission
independently.

The report measures elapsed seconds around the CLI process, excluding sign-in and grading.
The [Codex event definitions](https://github.com/openai/codex/blob/cfbdbdcc4a6308425c91e70d30fca332f1bdd530/codex-rs/exec/src/exec_events.rs)
and [JSONL writer](https://github.com/openai/codex/blob/cfbdbdcc4a6308425c91e70d30fca332f1bdd530/codex-rs/exec/src/event_processor_with_jsonl_output.rs)
define the single-turn receipt. Cached input is part of input. Reasoning is part of output.
Ignore cumulative updates. Missing or invalid counts remain null. Tool counts cover distinct
completed tool items. Repeated reads count only successful MCP file reads with the same
server and literal path. Without such events this metric is unavailable. Do not infer
total file access or subscription savings.

### Compare independent sessions

Use the writable pairs `validation` (Python), `native` (C++), `annotations` and
`introductions`. Check validation before mutation, C++ predicates and public errors.
Judge retained explanations in each project's terminology.

Use one evaluator revision to compare the candidate with `--baseline` (no skills) and
`--archive v0.4.0` (skills only from a trusted local revision). Preview with
`python scripts/evaluate.py audit.positive --archive v0.4.0 --json`. Test `--explicit`
separately because it changes the prompt. Verify actual discovery despite user skill
filters and disabled project instructions. Managed settings can affect context.

Match prompt digest, scenario, permissions, CLI and model settings. Record the environment
and rotate conditions across clean sessions. Report variation and failures. One comparison
is exploratory. Grade task quality before comparing usage. Describing a missing edit fails.
Count selection only from invocations or reads. Test order also requires event evidence.

Listing or fully reviewed success exits 0. Failure exits 1, blocked or invalid input exits 2
and incomplete assessment (including pair review) exits 3. Distinguish skipped cases from
unverified work. CI makes no model calls.

## Releases

Only [plugin.json](plugin.json) sets the version. Assess [consumer impact](skills/release/SKILL.md)
since the last confirmed final publication on this line, even with a patch in preparation.
Check GitHub drafts and tags separately. A target tag stops preparation.
Set `$published` to the confirmed version without the `v` prefix. For editorial changes
alone, expect no release. For other changes, supply all applicable impacts from `--help`.

```powershell
python scripts/version.py --published $published editorial
```

`--check` requires the target. `--sync` updates only this checkout's manifest.
Include earlier unpublished features when assessing a later fix. If the prepared
version exceeds the target, check for missing changes before editing. The tool checks
local tags and stops on prereleases. Confirm publication and compatibility independently.
Maintainers decide when to go stable.

For another product, `--manifest` reads explicit versions from `package.json` or a
literal CMake project declaration. Python 3.11+ also reads `pyproject.toml` and
`Cargo.toml`. Trace computed or inherited values to their owner.

[CI](.github/workflows/ci.yml) checks pull requests and pushes to `main` on Windows
and Linux. With full history, `python -I scripts/commits.py ci` checks the PR head or
push tip excluding the base or previous tip. Divergent histories need a common ancestor.
A new root is checked alone. If ancestry or the base is unavailable, recover the
previous tip and check an explicit range before resolving the CI boundary.

Release notes follow first-parent history from the last stable publication through the
tested commit. Write specific subjects that read well as bullets. A pull request merge
contributes its title. The generator groups changes under Added, Changed, Fixed, Research
and Breaking Changes, omitting empty sections and routine version preparation. Use a
separate `Research: <finding>` or `Breaking-Change: <migration>` trailer when needed. Keep
required attribution. A range with no entries links to the comparison. An initial
release with no entries has an empty body.

Only a successful push run at the current `main` tip can publish. CI requires complete
history without a version regression since the previous push. An unchanged version
can still ship after a failed check.

Linux compares two builds. The publisher checks the ZIP and checksum against the tested
revision's recorded version, sizes and SHA-256 digests. It compares each entry with the
checkout or generated guide and checks stable releases against tags and main history.
CI drafts `v<version>` at the tested commit without a separate tag and rechecks the
assets after publication.

Rerun an interrupted job at the same tip, or all jobs if outputs expired. CI resumes
its matching draft and uploads missing files only. For conflicting tags or drafts,
inspect the target and notes against the run, including asset digests and upload states.
Never replace a public release to retry a run.
