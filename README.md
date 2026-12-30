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

Open PowerShell in the Artificer repository or the extracted ZIP. Set `$project` to your
project root and `$skill` to the name of the skill you want.

```powershell
$project = 'C:\path\to\your-project'
$skill = 'engineering'
$destination = Join-Path $project ".agents\skills\$skill"
if (Test-Path -LiteralPath $destination) { throw "Already installed at $destination" }
New-Item -ItemType Directory -Force -Path "$project\.agents\skills" | Out-Null
Copy-Item -LiteralPath ".\skills\$skill" -Destination $destination -Recurse
```

Open the project in Codex. Select the skill from `/skills` or name it in a request.

```text
$engineering Fix read_records dropping the last record when a file lacks a trailing newline.
```

Expect a fix with a regression case and a record of which checks ran. If Codex can't find
the skill, check for `.agents/skills/engineering/SKILL.md` in the project and restart Codex.
If the destination already exists, compare the folders before replacing local edits.

To check a specific failure path as part of a repair, install `verification` as well.

```text
$engineering $verification Fix snapshot restore. Check that rejected saves leave state unchanged.
```

## Check and package

From the source repository, use a Python 3.10 or newer virtual environment. CI uses Python 3.12.

```powershell
python -m pip install -r requirements-dev.txt
python scripts/validate.py
python -m unittest discover -s tests -v
python scripts/package.py
```

Validation reports the skill count and a SHA-256 digest of the package inputs. Correct any
reported errors and rerun the check. Test assistant behavior separately in the target project.

Packaging writes `dist/artificer-<version>.zip` and a matching `.zip.sha256` file. This checksum
covers the entire ZIP, including the generated installation guide. The guide lists the files
covered by the source digest.

## Releases

Set the version in [plugin.json](plugin.json). A push to `main` starts the
[release workflow](.github/workflows/release.yml). After validation and tests pass, the
workflow compares two builds and verifies the checksum. It publishes the ZIP and checksum
under `v<version>` unless that release already exists. Published releases stay unchanged.
If an interrupted upload left a draft, inspect it and finish or remove it before retrying.

[Contributor instructions](AGENTS.md) · [MIT license](LICENSE) · [Tome.ml](https://tome.ml)
