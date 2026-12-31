# Working on Artificer

Artificer gives coding agents portable guidance for software engineering and experimental
research. Write defaults that respect the user's request and the project's requirements.

Use requested skills and only those needed for uncovered decisions. Reuse evidence between
them. Resolve ambiguity from local sources. Silently discard only redundant background.
Keep all obligations and incorporate later corrections. Preserve concise requests as written.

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

Use plain technical English without formulaic introductions or rhetorical triads. Check for
patterns that span sentences, keeping lists where each item matters. A minimal example should show
the expected result and how to recover from a likely failure. Give counts and units for
comparisons, distinguishing measurements from estimates and planned work.

Reserve source comments for non-obvious constraints. Preserve licenses and tool directives.

## Maintain the repository

Record the starting revision and inspect both diffs. Preserve user edits and Git identity.
When user instructions or project policy authorize local commits, finish one reversible
change with its tests and documentation. Review the working tree, stage explicit paths
or hunks and read the full staged diff. Commit and confirm the patch in history before
starting independent work. Continue without renewed permission. Leave inseparable edits
uncommitted and explain the conflict. Respect hooks and the testing schedule. Review the
introduced range during final verification.

Write one specific imperative subject in sentence case, at most 72 Unicode code points.
Omit prefixes and final punctuation. Keep required attribution. Check the subject against
the staged change, including whether an independent change deserves its own commit.

Keep the skill index and installation instructions in the sole root [README.md](README.md).
Development tools belong in `scripts/` and regression cases in `tests/`. Reuse existing tools unless a
recurring need justifies a dependency. Preserve unrelated changes.

Read tests and prepare coverage during implementation. When adding a skill, update the
inventory and add a realistic request with a nearby counterexample in `tests/scenarios.json`.
Review the description against both tasks. Supply self-contained requests and observable
checks for each. Keep grading criteria out of the prompt. Run live evaluations only when
requested, separately from deterministic tests. Record selection apart from task quality.
Keep writable fixtures small and their independent checks outside the submitted files.
Follow the [evaluation guide](CONTRIBUTING.md#evaluate-agent-behavior) for paired runs.

Run `scripts/check_standards.py` from this checkout in final verification. It includes
prose checks. Give new rules a failing example and a legitimate counterexample. Keep
contextual findings advisory and external tools opt-in. Never rewrite a target project.

Unless explicitly directed otherwise, defer executable checks to final verification.
The [check and package instructions](CONTRIBUTING.md#check-and-package) cover the manifest and
local links. Also try the examples and copy each changed skill into a clean project on its
own. Reread generated prose in context. When reporting results, distinguish file checks and
scenario review from observed assistant behavior. Include failures and unverified work.

Only `plugin.json` sets the release version. Compare distributed behavior since the last
confirmed publication. A skill edit can change the product. Separate version preparation
from publication and check for existing drafts or tags. Compare ZIPs and checksums from
two builds with identical inputs. Inspect the package for private data or local settings.
Keep development files out. A push to `main` can publish the release. Keep preparation
local unless publication is authorized.
