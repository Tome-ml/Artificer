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

If your client offers the Artificer [plugin](https://developers.openai.com/plugins/),
install it from the plugin directory for the full collection. For standalone skills, start
PowerShell in the checkout or extracted ZIP. To share a skill, set `$project` to the project root.

```powershell
$project = 'C:\path\to\your-project'
$skill = 'engineering'
$destination = Join-Path $project ".agents\skills\$skill"
if (Test-Path -LiteralPath $destination) { throw "Already installed at $destination" }
New-Item -ItemType Directory -Force -Path "$project\.agents\skills" | Out-Null
Copy-Item -LiteralPath ".\skills\$skill" -Destination $destination -Recurse
```

### Install for the current Windows user

For work across repositories, link each skill to a maintained checkout. Use PowerShell
7.2 or newer from that checkout. Set `$copy = $true` for an independent snapshot or if
Windows denies link creation. Copying into your profile needs no administrator rights.

```powershell
$source = (Resolve-Path -LiteralPath '.\skills' -ErrorAction Stop).Path
$target = Join-Path $HOME '.agents\skills'
$copy = $false
New-Item -ItemType Directory -Path $target -Force -ErrorAction Stop | Out-Null
$installed = Get-ChildItem -LiteralPath $target -Force
foreach ($folder in Get-ChildItem -LiteralPath $source -Directory) {
    $entry = Join-Path $folder.FullName 'SKILL.md'
    if (-not (Test-Path -LiteralPath $entry -PathType Leaf)) { continue }
    $path = Join-Path $target $folder.Name
    $existing = $installed | Where-Object Name -EQ $folder.Name
    if ($existing) {
        if ($existing.LinkType -eq 'SymbolicLink' -and
            $existing.ResolveLinkTarget($true).FullName -eq $folder.FullName) {
            Write-Output "Already linked at $path"
        } else {
            Write-Warning "Conflict at $path. Compare it with $($folder.FullName) first."
        }
        continue
    }
    if ($copy) {
        Copy-Item -LiteralPath $folder.FullName -Destination $path -Recurse -ErrorAction Stop
    } else {
        try {
            New-Item -ItemType SymbolicLink -Path $path -Target $folder.FullName -ErrorAction Stop
        } catch {
            throw "Cannot link $path. Check link permissions or rerun in copy mode. $_"
        }
    }
}
```

Linked skills follow checkout edits. Rerun for new folders. Moving or deleting the checkout
breaks its links. To remove or retarget one, inspect it with `Get-Item -LiteralPath $path`
after setting `$path` to that link. Confirm its target and remove just the link with
`Remove-Item -LiteralPath $path` in PowerShell 7. For a copy, compare local edits and move
that folder outside the skills directory as a backup. Rerun in copy mode to update it.
Leave other skills in place. Uninstall plugins through the client that installed them.

### How selection works

[Codex scans](https://developers.openai.com/codex/skills) project `.agents/skills` folders
up to the repository root and `$HOME/.agents/skills` for the current user. Duplicate names
can appear separately, including copies supplied by plugins. Check for an existing
installation before adding another. Independent cloud environments need their own setup.

In the CLI, open `/skills` to confirm discovery. If a skill is missing, check the folder
for `SKILL.md` and restart Codex. Codex can select a relevant skill automatically.
An entry in the picker shows availability. Look for an invocation or a read of its
instructions in the session to confirm use. To request it directly, type `$`.

```text
$engineering Fix read_records dropping the last record when a file lacks a trailing newline.
```

Expect a regression case and a report of the checks run. You can combine skills, for
example `$engineering $verification` for a repair with a specific recovery check.

Starting with CLI 0.176.0, the initial list normally includes names and locations only.
The [CLI skills guide](https://developers.openai.com/codex/skills#skill-descriptions-in-codex-cli)
documents an optional setting to include descriptions. In a compatible CLI, add it to
the existing features table in `~/.codex/config.toml` and restart. Other clients may differ.

```toml
[features]
omit_skill_descriptions = false
```

Codex reads [global instructions](https://developers.openai.com/codex/guides/agents-md)
from its home (normally `~/.codex/AGENTS.md`) and applies project instructions down to
the working directory. Closer instructions take precedence. A Tome.ml project can use
this short `AGENTS.md` entry.

```text
Select relevant Artificer skills automatically. Follow this repository's requirements
and use the conventions in maintained code for new work. Prepare regression coverage
as you edit. Run checks only during final verification. Write concise technical prose
and remove rhetorical triads while preserving necessary lists.
```

## Check and package

From the source repository, use a Python 3.10 or newer virtual environment. CI uses Python 3.12.

```powershell
python -m pip install -r requirements-dev.txt
python scripts/validate.py
python -m unittest discover -s tests -v
python scripts/package.py
```

Validation checks the manifest, local links and skill files. It checks scenario structure
and reports the SHA-256 digest of the distribution inputs. Review each skill against
both tasks in [its scenario pair](tests/scenarios.json) to assess the wording and scope.

Packaging writes `dist/artificer-<version>.zip` and a matching `.zip.sha256` file. This checksum
covers the entire ZIP, including the generated installation guide. The guide lists the files
covered by the source digest.

## Evaluate behavior

Use the same environment. Listing and previewing tasks make no model calls.

```powershell
python scripts/evaluate.py
python scripts/evaluate.py engineering
python scripts/evaluate.py engineering.nearby --explicit
python scripts/evaluate.py all --json
```

A skill selects its pair. Use `.positive` or `.nearby` to select one request. For manual
evaluation, add `--record --json` and redirect stdout to a temporary file. Start a fresh
disposable project with only the Artificer skills available. Send just the displayed
request, keeping the label and checks private. Repeat with `--explicit` in a new session.
Record what you observed for each run, including the model and any inherited guidance.

For a live response, set `$model` to an authorized model ID from your ChatGPT Codex account.
This uses your allowance. Review the response on stderr and enter only sanitized observations.
Keep stderr out of saved reports.

```powershell
python scripts/evaluate.py publication.positive --codex $model --record --json
```

The native [Codex CLI](https://developers.openai.com/codex/cli/reference) runs once per
request with a temporary copy of the skills. It uses your existing ChatGPT sign-in
and sends the request and available skill context to OpenAI. It ignores the user
`config.toml` for `exec`. Shell access and delegation are disabled. This limits implicit
skill reads on some versions. Use the manual procedure for tasks requiring execution
or if CLI access is unavailable. Never start another agent or the evaluator inside a session.

Record selection only with direct evidence. Leave it unobserved otherwise. Judge the
work against every check, including any conflicts from other skills. A response alone
requires human review. Compare `audit.nearby` with `simplification.nearby` across fresh
projects for validation order and API compatibility. Compare `release.nearby` with
`publication.positive` for accuracy and editing judgment. Wording can differ.

For a baseline, repeat the implicit request without Artificer in an isolated profile
only if already available. Keep the model and settings fixed. Record normal Tome.ml
sessions separately. Global guidance or other installed skills can explain a good result.
Leave causal comparisons unverified if you cannot isolate them.

Exit 0 means the listing succeeded or all tasks passed review. Blocked runs and input errors exit 2,
observed failures exit 1, and other incomplete work (including previews) exits 3.

## Releases

Set the version in [plugin.json](plugin.json). The [workflow](.github/workflows/release.yml)
runs deterministic checks on Windows and Linux for pull requests and pushes to `main`.
Linux compares two builds. Only a successful push run on `main` can publish. The publishing
job verifies the transferred ZIP against the original checksum and manifest before
publishing it with the checksum under `v<version>`. Published releases stay unchanged.
Inspect drafts or conflicting tags before retrying an interrupted run.

[Contributor instructions](AGENTS.md) · [MIT license](LICENSE) · [Tome.ml](https://tome.ml)
