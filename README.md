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
Each skill explains how to make a decision and what evidence to check. You can give an
agent a development objective and review the resulting patch with its verification results.

## Features

- An agent can keep a defect fix together with its regression coverage and documentation.
  With permission, it commits each fix before starting independent work.
- Release guidance helps the agent choose a version from changes since publication and
  identify missing evidence before you decide whether to ship.
- Research skills help distinguish an observed result from what a study can support.

Installing skills grants no Git permissions. The ZIP includes an optional commit validator.
Each repository chooses whether to enable its hook or CI checks.

## Example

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

Check `/skills` in a fresh CLI session after adding skills. Seeing files on disk alone
doesn't confirm discovery. Codex may choose a relevant skill automatically. Confirm use
from the session's invocation or file-read evidence. Request a skill explicitly with `$`.
If a skill is missing, check its folder name and `SKILL.md`. Remove duplicates and restart.
See the [Codex skills guide](https://developers.openai.com/codex/skills) for discovery settings.

When active, a skill helps the agent focus on the requested outcome without printing a
rewritten prompt or calling another model. It cannot recover tokens already sent or
intercept every request. For a project default, add this to an existing `AGENTS.md`.

```text
Honor named skills. Add only those needed for remaining decisions and share evidence
without recursive handoffs. Silently combine equivalent instructions. Preserve the full
request when uncertain, including corrections, literals, output and all constraints.
```

### Standing local permission

To authorize local commits across tasks, adapt this rule in the project's `AGENTS.md`.

```text
For requested edits, commit each independent change locally with its tests and docs
before starting the next. Review both diffs and confirm each commit. Preserve my edits
and follow the testing schedule. No remote actions, tags or history rewrites.
```

A review or a request for a subject alone leaves the repository untouched.

## Check commits

The checkout and ZIP include `scripts/commits.py`. Use Python 3.10+ with Git on PATH.
From a repository root with the script at that path, run the applicable command.
Replace `HEAD~2` with the last commit to exclude and use your own message file.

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

Use a trusted checkout or extracted ZIP that will stay in place. Start there and replace
the example path with the target repository. Repeat for each checkout.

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

### Adopt in another repository

Semblance and Human Factor can share the same validator without changing product versions
or the Semblance dependency. To enforce the rule in each project's `ci.yml`, use full
history (`fetch-depth: 0`) in a read-only job for pushes and pull requests. Check out a
reviewed Artificer revision by full SHA in a separate directory named `artificer`.
Run `python -I artificer/scripts/commits.py ci` from the consumer root after Python setup.
Keep publication permissions out of this job. See [range handling](CONTRIBUTING.md#releases).

## Check and package

Follow the [contributor guide](CONTRIBUTING.md#check-and-package) for checkout checks
and reproducible builds. See [agent evaluation](CONTRIBUTING.md#evaluate-agent-behavior)
for live sessions.
A push to `main` can publish a release. See [release preparation](CONTRIBUTING.md#releases).

[Agent instructions](AGENTS.md) · [Tome.ml](https://tome.ml)

<p align="center">
  <a href="https://tome.ml">
    <img src=".github/assets/tome.ml-logos.gif" alt="Tome.ml" width="170">
  </a>
</p>
