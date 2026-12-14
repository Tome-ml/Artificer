<p align="center">
  <img src="assets/logo.png" alt="Artificer" width="256">
</p>

Artificer is a collection of skills for software engineering and experimental research.

## Choose a skill

| Task | Skill |
| --- | --- |
| Change software or investigate performance | [engineering](skills/engineering/SKILL.md) |
| Connect a running application to external tools | [runtime-integration](skills/runtime-integration/SKILL.md) |
| Find prior work or check a novelty claim | [research](skills/research/SKILL.md) |
| Plan an experiment before collecting results | [experiment-design](skills/experiment-design/SKILL.md) |
| Develop or diagnose a model | [machine-learning](skills/machine-learning/SKILL.md) |
| Build a repeatable simulation or replay | [simulation](skills/simulation/SKILL.md) |
| Compare measured results and uncertainty | [benchmarking](skills/benchmarking/SKILL.md) |
| Check technical claims against evidence | [audit](skills/audit/SKILL.md) |
| Write technical material from evidence | [publication](skills/publication/SKILL.md) |

## Use in Codex

Copy the skill folder into your project's `.agents/skills/`. From this repository in PowerShell:

```powershell
$project = 'C:\path\to\your-project'
New-Item -ItemType Directory -Force -Path "$project/.agents/skills" | Out-Null
Copy-Item -LiteralPath './skills/engineering' -Destination "$project/.agents/skills/" -Recurse
```

In that project, invoke `$engineering` or select it from `/skills`:

```text
$engineering Fix read_records dropping the final record when a file has no trailing newline. Add a regression check.
```

Expect a focused fix and a regression check. The assistant should identify any tests it could not run. If Codex does not list the skill, check `.agents/skills/engineering/SKILL.md` and restart Codex.

## Check and package

From this directory, use Python 3.10 or newer in a virtual environment:

```powershell
python -m pip install -r requirements-dev.txt
python scripts/validate.py
python -m unittest discover -s tests -v
python scripts/package.py
```

Validation reports the skill count and any source errors. Resolve the errors and rerun before packaging.

Packaging writes a ZIP and `.zip.sha256` checksum to `dist/`, excluding development tools and local settings. Test installation in the target assistant separately.

## Automatic releases

Push to `main` to run the checks and package the version in `plugin.json`. If they pass, the [release workflow](.github/workflows/release.yml) publishes the ZIP with its checksum under a tag such as `v0.1.0`.

Existing releases stay unchanged. Update `version` in `plugin.json` before pushing a new release. If a failed upload leaves a draft, finish or delete that draft in GitHub Releases, then rerun the failed workflow.

Contributors: follow [AGENTS.md](AGENTS.md). [MIT license](LICENSE), [Tome.ml](https://tome.ml).
