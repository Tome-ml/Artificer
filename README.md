<p align="center">
  <img src="assets/logo.png" alt="Artificer" width="256">
</p>

Artificer is Tome.ml's collection of software engineering and experimental research skills
for coding agents. Each skill gives the agent guidance you can reuse across projects, from
reproducing a defect to comparing experimental results.

## Choose a skill

Each skill works on its own. For example, `coding-standards` supplies naming defaults while
respecting the project's public interfaces and formatter settings. Enforcement depends on
the tools configured in the project.

### Software engineering

| Task | Skill |
| --- | --- |
| Implement a feature or fix a known defect | [engineering](skills/engineering/SKILL.md) |
| Apply the project's coding conventions | [coding-standards](skills/coding-standards/SKILL.md) |
| Decide who owns state across module boundaries | [architecture](skills/architecture/SKILL.md) |
| Place files or reorganize a repository | [organization](skills/organization/SKILL.md) |
| Remove complexity while preserving behavior | [simplification](skills/simplification/SKILL.md) |
| Clean up comments and API docstrings | [comments](skills/comments/SKILL.md) |
| Connect a component to its host | [runtime-integration](skills/runtime-integration/SKILL.md) |
| Plan regression coverage and verify a change | [verification](skills/verification/SKILL.md) |
| Prepare and check a versioned distribution | [release](skills/release/SKILL.md) |

### Experimental research

| Task | Skill |
| --- | --- |
| Find prior work or assess a novelty claim | [research](skills/research/SKILL.md) |
| Plan a study before examining outcomes | [experiment-design](skills/experiment-design/SKILL.md) |
| Develop or evaluate models and learned policies | [machine-learning](skills/machine-learning/SKILL.md) |
| Build a repeatable simulation or replay | [simulation](skills/simulation/SKILL.md) |
| Compare performance and estimate uncertainty | [benchmarking](skills/benchmarking/SKILL.md) |

### Review and communication

| Task | Skill |
| --- | --- |
| Assess the evidence for a claim or release decision | [audit](skills/audit/SKILL.md) |
| Write documentation or report research findings | [publication](skills/publication/SKILL.md) |

## Use in Codex

If your client offers Artificer, install it from the plugin directory. For standalone use,
open PowerShell in a checkout or extracted ZIP. To share one skill with a project, set
`$project` to its root.

```powershell
$project = 'C:\path\to\your-project'
$folder = Join-Path $project '.agents\skills'
New-Item -ItemType Directory -Path $folder -Force -ErrorAction Stop | Out-Null
if (Get-ChildItem -LiteralPath $folder -Force | Where-Object Name -EQ 'engineering') {
    throw 'Compare the existing engineering skill before installing.'
}
Copy-Item -LiteralPath '.\skills\engineering' -Destination $folder -Recurse -ErrorAction Stop
```

### Develop across Windows projects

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
first example with `$project = $HOME` for individual user copies. Back up local edits
outside the skills directory before replacing a copy. Configure cloud environments separately.

### Selection

Check `/skills` in a fresh CLI session after adding skills. Seeing files on disk alone
doesn't confirm discovery. Codex may choose a relevant skill automatically. Confirm use
from the session's invocation or file-read evidence. Request a skill explicitly with `$`.

```text
$engineering Fix read_records dropping the last record when a file lacks a trailing newline.
```

Expect a regression case and a report of the checks run. CLI 0.176.0 and later normally
list names and locations initially. The [CLI guide](https://developers.openai.com/codex/skills#skill-descriptions-in-codex-cli)
describes adding `omit_skill_descriptions = false` under `[features]` in
`~/.codex/config.toml` and restarting to include descriptions.

[Global instructions](https://developers.openai.com/codex/guides/agents-md) normally live in
`~/.codex/AGENTS.md`. More specific project instructions take precedence. For example,

```text
Select relevant Artificer skills automatically. Follow local project requirements and
maintained code conventions. Run checks only in final verification. Write concise
technical prose and remove rhetorical triads while preserving necessary lists.
```

## Check commits

The checkout and ZIP include `scripts/commits.py`. Use Python 3.10+ with Git on PATH.
From a repository root with the script at that path, run the applicable command.
Replace `HEAD~2` with the last commit to exclude.

```powershell
python scripts/commits.py subject "Reject duplicate feedback in restored snapshots"
python scripts/commits.py file "commit message.txt"
python scripts/commits.py commit HEAD
python scripts/commits.py range HEAD~2 HEAD
```

Use one imperative subject in sentence case. The limit is 72 Unicode code points before
the line ending, including Git-generated subjects. Omit Conventional Commit prefixes and
terminal punctuation. Keep required attribution trailers. Standard merge and revert
messages can retain their bodies, as can autosquash messages. Other generated commits
follow ordinary rules. Rewrite long subjects without truncating them.

Exit 0 means the mechanical checks passed. Exit 1 reports violations. Exit 2 means input
or history was unavailable or invalid. Review the diff for meaning and atomicity. For
example, `Update docs` fits the limit but fails to identify the correction.

### Optional local hook

Use a trusted, stable checkout or extracted ZIP. From its root, choose one target checkout.
Replace the example path. For Semblance and Human Factor, repeat the target step in each
repository. No dependency or version change is needed.

\`\`\`powershell
$validator = (Resolve-Path -LiteralPath 'scripts/commits.py').Path
Set-Location -LiteralPath 'C:\path\to\Human Factor'
python $validator install
if ($LASTEXITCODE -eq 0) { git hook run commit-msg -- .git/COMMIT_EDITMSG }
\`\`\`

\`\`\`sh
validator="$PWD/scripts/commits.py"
cd "/path/to/Semblance" || exit
python3 "$validator" install && git hook run commit-msg -- .git/COMMIT_EDITMSG
\`\`\`

For the hook check, substitute an existing UTF-8 message file if there is no previous
commit message. With Git 2.36+ a valid message exits 0. A 73-character subject should
exit 1. The hook checks metadata only. It uses the selected interpreter and script by
absolute path. Linked worktrees share the installation. CI needs a separate check.

Remove with `python $validator remove` or `python3 "$validator" remove` from the target.
Use the original interpreter and script path. Before moving either, remove the hook and
reinstall afterwards. An in-place update uses the new script on the next commit.
If a path disappears, restore it or inspect the wrapper before removing it manually.

Installation preserves existing hooks and refuses configured `core.hooksPath` locations.
For an existing hook, have its owner invoke the trusted validator with `file "$1"` after
the other successful checks and propagate failure. Removal only deletes an exact match.

## Check and package

The optional tools require the source checkout and a Python 3.10+ virtual environment.
CI uses Python 3.12. From the checkout, pass a project path to inspect another repository.

```powershell
python -m pip install -r requirements-dev.txt
python scripts/check_prose.py README.md
python scripts/check_standards.py
python scripts/check_standards.py '..\another project' --tool ruff --json
python scripts/validate.py
python -m unittest discover -s tests -v
python scripts/package.py
```

Standards checks include prose. They inspect maintained text for whitespace and encoding
issues, check local Markdown links and flag ambiguous paths. Git supplies tracked and
nonignored files. Outside Git, discovery skips common dependency and build folders.
EditorConfig support covers common filename patterns and basic text settings.
Review indentation and private Python names against the project's conventions.

Prose checks cover Markdown and the descriptions of skills and plugins. In Python they
read comments and docstrings, plus literal exception messages. Other source coverage
is limited to full-line comments with recognized prefixes. The checker flags likely
rhetorical triads, including repeated sentence openings. It also looks for stock
introductions and artificial contrasts. These heuristics can miss paraphrases or flag
necessary lists. Review notices call for a reader's judgment.
Exit 1 indicates violations. Exit 2 means checks were blocked. Review notices alone exit 0.

External tools run only with `--tool NAME` or `--require NAME` (block if unavailable).
Use trusted executables on PATH with the project's pinned versions. See `--help` for names.
Run Clippy, clang-tidy and PSScriptAnalyzer through the project's own trusted workflow.
The checker reports these as unsupported because they can require build or script execution.

Use the [evaluation guide](tests/README.md) for separate live runs and fixture comparisons.
Validation reports a digest of the package inputs. The checksum beside
`dist/artificer-<version>.zip` covers the full archive including the generated guide.

## Releases

Only [plugin.json](plugin.json) sets Artificer's version. Compare all changes on this
release line with the last confirmed publication. Check GitHub drafts and tags separately.
Use the [release skill](skills/release/SKILL.md) to judge consumer impact. For example,
with 0.3.0 published, an installation fix and a new supported skill capability together
warrant 0.4.0. Repeating the calculation gives the same target.

\`\`\`powershell
python scripts/version.py --published 0.3.0 fix skill-feature
\`\`\`

Use `--check` to require the target, or `--sync` to update only this checkout's manifest
after checking for conflicts. The tool checks local tags. It cannot confirm publication
or assess compatibility from Git history. Use the final release as the baseline even
when a patch is already prepared. Review prerelease promotion separately. For another
product, `--manifest` reads an explicit version from `package.json` or a literal CMake
project declaration. Reading `pyproject.toml` or `Cargo.toml` requires Python 3.11+.
Follow inherited or computed versions back to their owner.

The [CI workflow](.github/workflows/ci.yml)
runs deterministic checks on Windows and Linux for pull requests and pushes to `main`.
With a full checkout, `python -I scripts/commits.py ci` reads the GitHub event file.
It checks the PR head excluding base history, or the push tip excluding the previous
tip, including divergent updates with a common ancestor. A new root is checked alone.
For an initial branch with unknown ancestry or an unavailable base, validation stops.
Recover the previous tip and check an explicit range before resolving the CI boundary.

Linux compares two builds. Only a successful push run on `main` can publish. The publishing
job verifies the transferred ZIP against the original checksum and manifest before
publishing it with the checksum under `v<version>`. Published releases stay unchanged.
Inspect drafts or conflicting tags before retrying an interrupted run.

[Contributor instructions](AGENTS.md) · [MIT license](LICENSE) · [Tome.ml](https://tome.ml)
