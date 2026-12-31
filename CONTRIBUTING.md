# Contributing to Artificer

Work from a trusted checkout. Keep each change focused on one outcome. Read the
[skill format and testing policy](AGENTS.md) before editing. Include relevant scenarios
and user instructions with the implementation. Review the diff against the
[commit rules](README.md#check-commits).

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

If Windows denies link creation or your client cannot discover nested skills, use the
[standalone example](README.md#use-in-codex) with `$project = $HOME`. Back up local edits
outside the skills directory before replacing a copy. Configure cloud environments separately.

[Global instructions](https://developers.openai.com/codex/guides/agents-md) normally live in
`~/.codex/AGENTS.md`. More specific project instructions take precedence.
See [selection](README.md#selection) for a project default.

## Check and package

The optional tools require the source checkout and a Python 3.10+ virtual environment.
CI uses Python 3.12. Activate the environment at the repository root. Install dependencies
before editing. Run checks only in final verification.

```powershell
python -m pip install -r requirements-dev.txt
python scripts/check_prose.py README.md
python scripts/check_standards.py
python scripts/validate.py
python -m unittest discover -s tests -v
python scripts/package.py
```

Validation checks the sole root README for skill references and linked badges offline.
The release badge tracks GitHub's latest stable publication, which can lag behind
`plugin.json`. Keep the CI badge on main and preserve the monochrome flat-square style.
Validation compares simple Python command examples with literal argparse declarations.
Review combinations and run the examples separately. Standards checks include prose and
local Markdown links, including common heading anchors and HTML images. External URLs
need a separate check.
The checker also flags whitespace errors and ambiguous paths. Git supplies tracked and
nonignored files. Outside Git, discovery skips common dependency and build folders.
EditorConfig support covers common filename patterns and basic text settings.
Review indentation and private Python names against the project's conventions.

Prose checks cover Markdown and the descriptions of skills and plugins. In Python they
read comments and docstrings, plus literal exception messages. Other source coverage
is limited to full-line comments with recognized prefixes. The checker flags likely
rhetorical triads, including repeated sentence openings. It also looks for stock
introductions and artificial contrasts. These heuristics can miss paraphrases or flag
necessary lists. Review notices require reading the passage in context. Preserve technical
terms and deliberate repetition. A null byte in source text is a file error.
Exit 1 indicates violations. Exit 2 means checks were blocked. Review notices alone exit 0.

To inspect another project pass its root to `scripts/check_standards.py`. Add `--json`
for machine-readable results. External tools run only with `--tool NAME` or `--require NAME`
(block if unavailable).
Use trusted executables on PATH with the project's pinned versions. See `--help` for names.
Run Clippy, clang-tidy and PSScriptAnalyzer through the project's own trusted workflow.
The checker reports these as unsupported because they can require build or script execution.

Validation reports a digest of the package inputs. The checksum beside
`dist/artificer-<version>.zip` covers the full archive including the generated guide.
Keep distributed text in LF form so Git checkout settings cannot change the digest.
When changing the package allowlist, review `.gitattributes` as well.

## Evaluate agent behavior

[Scenarios](tests/scenarios.json) pair each skill with a neighboring task. Keep requests
self-contained and checks private. Preview cases without starting a model.

```powershell
python scripts/evaluate.py
python scripts/evaluate.py engineering
python scripts/evaluate.py engineering.nearby --explicit
python scripts/evaluate.py all --json
python scripts/evaluate.py --writable
python scripts/evaluate.py --writable validation
python scripts/evaluate.py --reviews engineering.index
```

For manual review, add `--record`. Send only the request to a fresh session in a disposable
project. Record the model and environment differences in the review note. Most decision cases
(`--reviews`) assess responses. The Git exercises require supervised execution.

Run `python scripts/evaluate.py --reviews engineering.incremental --record` for a disposable
repository without remotes. Use `engineering.standing` for project permission or
`engineering.uncommitted` for edits without staging. In a separate authorized session,
show the agent only the request and fixture. Supply the skill under review from outside
the fixture. Let a trusted operator apply one observed edit or local Git operation at a
time. Keep setup and Git configuration intact. Enter `next` after every operation, including
each commit, then `finish` at completion. Never batch actions. Reject an incomplete trace.

The observer checks actual patch contents and both user edits at each boundary. Review the
session for subject accuracy and test timing before grading. History alone cannot establish
edit order. CI exercises controlled operations, including retrospective splitting. The
shell-disabled live runner blocks these cases.

### Live runs

Only `--codex` starts the [Codex CLI](https://developers.openai.com/codex/cli/reference).
Each case sends the prompt and skill context to OpenAI using your ChatGPT allowance.
With explicit approval, set `$model` to the authorized model ID and try one case first.

```powershell
python scripts/evaluate.py publication.positive --codex $model --record
python scripts/evaluate.py --writable engineering.records --codex $model --explicit --json
python scripts/evaluate.py --writable validation --codex $model --record --json
```

Response runs are read-only. Each writable fixture uses a fresh project with protected skills.
Use a CLI with named permission profiles and direct patching (MXC on Windows). Shell tools
and delegation stay disabled. Record missing capabilities as blocked.

An empty `edit` list requires a byte-identical result. Only a move can specify removals.
To check stability, add `--repeat` to one live writable cleanup such as `comments.scores`.
This authorizes a second model call on the first submission in a fresh project after
successful file checks. Review the original result separately for correctness.

The parent compares every file with the original snapshot and checks edited files for prose
and formatting. Reports list changes outside the fixture contract and count added and removed
lines, including line ending changes. With `--record`, judge unnecessary edits within allowed
files against the request. Record constraint violations and regression outcomes separately.
Leave unknown counts blank. A recorded violation, unnecessary edit or failed regression
prevents a passing grade. Python probes run in a separate read-only Codex sandbox
without networking.
Review the meaning of test assertions and C++ boundary behavior yourself. Static declaration
checks cannot establish compiler compatibility.

Temporary projects are removed even on failure. Use `--keep` with a new directory outside the
checkout to retain fixture files. Treat submissions as untrusted code. With `--json`, stdout
contains the report. Keep stderr private and sanitize review notes.

The report measures elapsed seconds around the CLI process, excluding sign-in and grading.
The [Codex event definitions](https://github.com/openai/codex/blob/cfbdbdcc4a6308425c91e70d30fca332f1bdd530/codex-rs/exec/src/exec_events.rs)
and [JSONL writer](https://github.com/openai/codex/blob/cfbdbdcc4a6308425c91e70d30fca332f1bdd530/codex-rs/exec/src/event_processor_with_jsonl_output.rs)
define the single-turn receipt. Cached input is part of input. Reasoning is part of output.
Ignore cumulative updates. Missing or invalid counts remain null. Tool counts cover distinct
completed tool items. Repeated reads count only successful MCP file reads with the same
server and literal path. Without such events this metric is unavailable. Do not infer
total file access or subscription savings.

### Compare independent sessions

Compare the writable pairs `validation` (Python), `native` (C++), `annotations` and
`introductions`. Check validation before mutation and the C++ predicates. Compare public
error behavior and the explanations retained in each project's terminology.

From one fixed evaluator checkout compare the default candidate with `--baseline` (control
without skills) and `--archive v0.4.0` (skills from a trusted local Git revision). For example,
`python scripts/evaluate.py audit.positive --archive v0.4.0 --json` previews the selection.
Only the standalone instructions change. Archive code never runs. For manual runs supply
the indicated skills yourself. Use `--explicit` separately since it changes the prompt.

Match the scenario, prompt digest, evaluator revision, permissions, CLI and model settings.
Use a clean checkout and record the actual environment. Rotate condition order across fresh
sessions and report variation and failures. Compare task quality before interpreting usage.
A single comparison is exploratory. The evaluator filters user skills by path and disables
project instructions. Check actual discovery since managed settings can affect context.

Inspect each check before marking success. A response describing a missing edit fails.
Record selection only from observed invocations or reads. Leave it unobserved for self-reports.
Test order also needs event evidence.

Listing or fully reviewed success exits 0. Failure exits 1, blocked execution or invalid input
exits 2 and incomplete assessment (including pair review) exits 3. Distinguish skipped cases
from unverified work. CI makes no model calls.

## Releases

Only [plugin.json](plugin.json) sets Artificer's version. Compare all changes on this
release line with the last confirmed publication. Check GitHub drafts and tags separately.
Use the [release skill](skills/release/SKILL.md) to judge consumer impact. For example,
while preparing 0.5.0 from published 0.4.0, support for incremental local commits counts
as a new skill capability. Substitute the confirmed publication and reviewed impacts for
your release line. A tag for the target stops preparation.

```powershell
python scripts/version.py --published 0.4.0 skill-feature
```

Use `--check` to require the target, or `--sync` to update only this checkout's manifest
after checking for conflicts. The tool checks local tags. It cannot confirm publication
or assess compatibility from Git history. Use the final release as the baseline even
when a patch is already prepared. Review prerelease promotion separately. For another
product, `--manifest` reads an explicit version from `package.json` or a literal CMake
project declaration. Reading `pyproject.toml` or `Cargo.toml` requires Python 3.11+.
Follow inherited or computed versions back to their owner. The tool leaves the first
stable release decision to the maintainer.

The [CI workflow](.github/workflows/ci.yml) runs deterministic checks on Windows and Linux
for pull requests and pushes to `main`.
With a full checkout, `python -I scripts/commits.py ci` reads the GitHub event file.
It checks the PR head excluding base history, or the push tip excluding the previous
tip, including divergent updates with a common ancestor. A new root is checked alone.
For an initial branch with unknown ancestry or an unavailable base, validation stops.
Recover the previous tip and check an explicit range before resolving the CI boundary.
Publication also requires a complete main history with no version regression since the
previous push. An unchanged version can still ship after a failed check.

Release notes follow first-parent history from the last stable publication through the
tested commit. Write specific subjects that read well as bullets. A pull request merge
contributes its title. The generator groups changes under Added, Changed, Fixed, Research
and Breaking Changes, omitting empty sections and routine version preparation. Use a
separate `Research: <finding>` or `Breaking-Change: <migration>` trailer when needed. Keep
required attribution. A range with no entries links to the comparison. An initial
release with no entries has an empty body.

Linux compares two builds. Only a successful push run on `main` can publish. The build
records the tested revision and version with both files' sizes and SHA-256 digests in a
job output. The publishing job checks the downloaded files against that record and
compares each ZIP entry with the checkout or generated guide. It publishes those same
files under `v<version>`. Published releases stay unchanged.

The publishing job checks the stable releases against remote tags and main history.
It creates a draft for the tested commit without creating a separate tag. Only the current
main tip can publish. CI checks the uploaded assets again after publication.

After an interruption, rerun the failed job for the same main tip. CI resumes its own
matching draft and uploads only missing files. If build outputs are unavailable, rerun
all jobs. A conflicting tag or a draft for another revision requires maintainer review.
Compare the target and generated notes with the run, then inspect asset digests and
upload states. CI leaves conflicts intact. Never replace a public release to retry a run.
