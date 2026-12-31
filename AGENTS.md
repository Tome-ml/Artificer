# Working on Artificer

Use requested skills and only those needed for uncovered decisions. Share evidence
between them. Resolve ambiguity locally. Silently discard only redundant background.
Preserve concise requests and all obligations, including later corrections.

## Write a standalone skill

Each skill covers one decision or deliverable. Start its description with a concrete verb
that distinguishes the result from nearby tasks. The body should explain how to make the
decision and how to tell when the work is complete.

In `skills/<name>/SKILL.md`, the name must match the folder exactly. Use lowercase letters
or digits with single hyphens between words. The frontmatter between `---` lines contains
only `name: <name>` followed by `description: "..."` on the next line. Quote the description
as a single JSON string.

A copied folder must work without this file or other skills. Avoid dependencies on private
infrastructure or a prescribed sequence. Application code and data belong in the consuming
project with its setup instructions. Before adding a resource, check the package allowlist
and tests. The resource must solve a recurring problem the text cannot handle.

Avoid formulaic introductions and rhetorical triads, including across sentences. Keep
necessary lists. Give examples a checkable result and recovery step. Label estimates and
include units for measurements.

## Maintain the repository

Keep skill discovery and installation in the sole root [README](README.md). Maintain
development procedures in [CONTRIBUTING.md](CONTRIBUTING.md) and the standalone ZIP
guide in [scripts/package.py](scripts/package.py). Consolidate at the owner. Leave
accurate text alone, even if the diff is empty. Avoid implementation reports and
duplicate release histories.

Keep tools in `scripts/` and regression cases in `tests/`. For a new skill, update the
inventory and add a realistic request with a nearby counterexample in
[tests/scenarios.json](tests/scenarios.json). Check the description against both tasks.
Keep prompts self-contained and grading criteria private. Store independent checks
outside writable submissions.

With local commit authority, record HEAD and inspect both diffs. Preserve user edits
and identity. Finish one reversible change with its tests and docs. Stage explicit
paths or hunks and review the full staged diff against the [subject rules](README.md#check-commits).
Commit and confirm each patch before independent work. Leave inseparable edits
uncommitted and explain the conflict. Respect hooks and review the introduced range.

## Verification

Defer executable checks to final verification unless explicitly directed otherwise.
Run the [checkout checks](CONTRIBUTING.md#check-and-package), including
`scripts/check_standards.py`. Give new rules a failing case and a valid counterexample.
Keep contextual findings advisory and external tools opt-in. Never rewrite a target
project.

Try examples and copy each changed skill into a clean project on its own. Run
[live evaluations](CONTRIBUTING.md#evaluate-agent-behavior) only on request.
Distinguish file checks from observed behavior. Report selection separately from
quality and identify failures and unverified work.

Skill edits can change distributed behavior. Follow [release preparation](CONTRIBUTING.md#releases)
using `plugin.json`. Compare ZIPs and checksums from two identical builds. Exclude private
data and development files. A push to `main` can publish. Keep preparation local unless
publication is authorized.
