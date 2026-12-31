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
`~/.codex/AGENTS.md`. More specific project instructions take precedence. For example,

```text
Select relevant Artificer skills automatically. Follow local project requirements and
maintained code conventions. Run checks only in final verification. Write concise
technical prose and remove rhetorical triads while preserving necessary lists.
```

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

Validation checks README skill references and the workflow badge. It compares simple
Python command examples with literal argparse declarations. Review argument combinations
and run the examples separately. Standards checks include prose and local Markdown links,
including common heading anchors and HTML images. External URLs need a separate check.
The checker also flags whitespace errors and ambiguous paths. Git supplies tracked and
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

To inspect another project pass its root to `scripts/check_standards.py`. Add `--json`
for machine-readable results. External tools run only with `--tool NAME` or `--require NAME`
(block if unavailable).
Use trusted executables on PATH with the project's pinned versions. See `--help` for names.
Run Clippy, clang-tidy and PSScriptAnalyzer through the project's own trusted workflow.
The checker reports these as unsupported because they can require build or script execution.

Use the [evaluation guide](tests/README.md) for separate live runs and fixture comparisons.
Validation reports a digest of the package inputs. The checksum beside
`dist/artificer-<version>.zip` covers the full archive including the generated guide.
Keep distributed text in LF form so Git checkout settings cannot change the digest.
When changing the package allowlist, review `.gitattributes` as well.

## Releases

Only [plugin.json](plugin.json) sets Artificer's version. Compare all changes on this
release line with the last confirmed publication. Check GitHub drafts and tags separately.
Use the [release skill](skills/release/SKILL.md) to judge consumer impact. For example,
with 0.3.0 published, an installation fix and a new supported skill capability together
warrant 0.4.0. Repeating the calculation gives the same target.

```powershell
python scripts/version.py --published 0.3.0 fix skill-feature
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

Linux compares two builds. Only a successful push run on `main` can publish. The publishing
job verifies the transferred ZIP against the original checksum and manifest before
publishing it with the checksum under `v<version>`. Published releases stay unchanged.
Inspect drafts or conflicting tags before retrying an interrupted run.
