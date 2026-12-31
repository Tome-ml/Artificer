<h1 align="center">
  <img src=".github/assets/artificer-logo.png" alt="Artificer" width="372">
</h1>

<div align="center">

[![Latest release](https://img.shields.io/github/v/release/Tome-ml/Artificer?label=version&color=111111&style=flat-square&labelColor=555555)](https://github.com/Tome-ml/Artificer/releases/latest)
[![CI](https://img.shields.io/github/actions/workflow/status/Tome-ml/Artificer/ci.yml?branch=main&label=CI&color=111111&style=flat-square&labelColor=555555)](https://github.com/Tome-ml/Artificer/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-111111?style=flat-square&labelColor=555555)](LICENSE)

[Skills](#choose-a-skill) · [Install](#use-in-codex) · [Commit checks](#check-commits) · [Contribute](CONTRIBUTING.md)

</div>

Artificer gives coding agents 16 skills for software engineering and experimental research.
Use the whole set or install a single skill.

## Features

- With your permission, the agent commits each fix with its regression tests and
  documentation before starting independent work.
- For versioned projects, the agent assesses all unpublished changes and can prepare
  a warranted version update with your permission.
- Research skills help distinguish an observed result from what a study can support.

Ask Codex to fix a reader in a project that contains `read_records`.

```text
$engineering Fix read_records dropping the last record when a file lacks a trailing newline.
```

Expect a regression case that fails on the original reader and a report of what ran.
If the agent cannot run the project, check which prerequisite was missing before relying
on the fix.

## Choose a skill

### Software engineering

| Task | Skill |
| --- | --- |
| Implement a feature or fix a known defect | [engineering](skills/engineering/SKILL.md) |
| Format code or review a commit subject | [coding-standards](skills/coding-standards/SKILL.md) |
| Decide who owns state across module boundaries | [architecture](skills/architecture/SKILL.md) |
| Place files or reorganize a repository | [organization](skills/organization/SKILL.md) |
| Remove complexity while preserving behavior | [simplification](skills/simplification/SKILL.md) |
| Clean up comments and API docstrings | [comments](skills/comments/SKILL.md) |
| Connect a component to its host | [runtime-integration](skills/runtime-integration/SKILL.md) |
| Plan regression coverage and verify a change | [verification](skills/verification/SKILL.md) |
| Choose a version and assess release readiness | [release](skills/release/SKILL.md) |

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

If your client offers Artificer, install it from the plugin directory. Otherwise extract
the ZIP from [Releases](https://github.com/Tome-ml/Artificer/releases/latest) or use a
trusted checkout. Copy the `skills` directory as `.agents/skills/artificer` in your
project if your client discovers nested folders. Check for existing installations first.

To install just one skill, replace the project path and run from the extracted root.

```powershell
$project = 'C:\path\to\your-project'
$folder = Join-Path $project '.agents\skills'
New-Item -ItemType Directory -Path $folder -Force -ErrorAction Stop | Out-Null
if (Get-ChildItem -LiteralPath $folder -Force | Where-Object Name -EQ 'engineering') {
    throw 'Compare the existing engineering skill before installing.'
}
Copy-Item -LiteralPath '.\skills\engineering' -Destination $folder -Recurse -ErrorAction Stop
```

```sh
project="/path/to/your-project"
folder="$project/.agents/skills"
mkdir -p "$folder" && mkdir "$folder/engineering" &&
  cp skills/engineering/SKILL.md "$folder/engineering/"
```

To upgrade, compare installed files with the original and back up any edits outside the
skills directory. Remove only the copy you installed before repeating setup. For a shared
Windows checkout, see [linked installation](CONTRIBUTING.md#develop-across-windows-projects).

### Selection

Check `/skills` in a fresh CLI session. If a skill is missing, check its folder name and
`SKILL.md`. Remove duplicates and restart. Codex can choose a skill automatically or you
can request one with `$`. Check the session for an invocation or file read to confirm use.
See the [Codex skills guide](https://developers.openai.com/codex/skills) for discovery settings.

Skills combine duplicate instructions after receiving your prompt. They don't intercept
requests or recover tokens already sent. For a project default, add this to `AGENTS.md`.

```text
Honor named skills. Add only those needed for remaining decisions and share evidence
without recursive handoffs. Silently combine equivalent instructions. Preserve the full
request when uncertain, including corrections, literals, output and all constraints.
```

### Standing local permission

Installation grants no Git permissions. To authorize local commits across tasks, adapt
this rule in a trusted project's `AGENTS.md` or your
[global instructions](https://developers.openai.com/codex/guides/agents-md).

```text
For requested implementation in repositories I maintain, apply relevant Artificer skills.
Stage only your changes. Review both diffs and commit each unit locally with its tests
and docs. Confirm the SHA and patch before unrelated work. Preserve my changes and
configured signing. Test only in final verification. No remote writes, tags or rewrites.
For versioned projects, assess changes since the latest verified stable publication
before final checks. I authorize warranted local version updates and dependent references.
```

An explicit restriction takes precedence. A review or a request for a subject alone
leaves the repository untouched.

## Check commits

The ZIP and checkout include an optional validator. Use Python 3.10+ with Git on PATH.
Run from the repository root, substituting your message file or last excluded commit.

```powershell
python scripts/commits.py subject "Reject duplicate feedback in restored snapshots"
python scripts/commits.py file "commit message.txt"
python scripts/commits.py commit HEAD
python scripts/commits.py range HEAD~2 HEAD
```

Write one imperative subject in sentence case within 72 Unicode code points, including
Git-generated subjects. Omit prefixes and terminal punctuation. Keep required trailers.
Standard merges, reverts and autosquash messages may retain their bodies.

Exit 0 means the mechanical checks passed, 1 reports violations and 2 means the check
was blocked. The validator checks the initial letter of ordinary subjects. Review the
verb and meaning against the patch. `Update docs` fits the limit but doesn't identify
the correction.

### Optional local hook

Start in a trusted checkout or extracted ZIP that will stay in place. Replace the
example path with the target repository.

```powershell
$validator = (Resolve-Path -LiteralPath 'scripts/commits.py').Path
Set-Location -LiteralPath 'C:\path\to\Human Factor'
python $validator install
if ($LASTEXITCODE -eq 0) { git hook run commit-msg -- .git/COMMIT_EDITMSG }
```

```sh
validator="$PWD/scripts/commits.py"
cd "/path/to/Semblance" || exit
python3 "$validator" install && git hook run commit-msg -- .git/COMMIT_EDITMSG
```

For `git hook run` (Git 2.36+), substitute a UTF-8 message file if needed. Expect 0 for
a valid message or 1 for a 73-character subject. Linked worktrees share the hook.
Installation refuses custom `core.hooksPath` locations and preserves existing hooks.
Their owner can run the validator with `file "$1"` after other checks and propagate failure.

The hook uses absolute paths. Before moving Python or the script, run
`python $validator remove` or `python3 "$validator" remove` from the target with the
original interpreter. Reinstall after moving. In-place updates take effect immediately.
Removal requires an exact match. Restore missing paths or inspect the wrapper manually.

### Adopt in another repository

For CI, fetch full history (`fetch-depth: 0`) in a read-only job for pushes and pull
requests. Check out a reviewed Artificer revision by full SHA in a separate `artificer`
directory. Local hooks don't apply to CI.
Run `python -I artificer/scripts/commits.py ci` from the consumer root after Python setup.
See [range handling](CONTRIBUTING.md#releases).

[Contributing](CONTRIBUTING.md) · [Agent instructions](AGENTS.md) · [MIT license](LICENSE)

<p align="center">
  <a href="https://tome.ml">
    <img src=".github/assets/tome.ml-logos.gif" alt="Tome.ml" width="170">
  </a>
</p>
