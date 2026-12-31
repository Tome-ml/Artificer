---
name: organization
description: "Choose where files belong or reorganize a repository while preserving published paths and resource discovery."
---

# Organization

Silently isolate the requested scope of the move or review from background.
Merge only clear duplicates. Keep concise or uncertain wording, full scope, exact details,
acceptance criteria, output format, permissions and test timing. Apply corrections in context.

For a targeted move, find out how consumers locate the affected files. For a full review,
account for the purpose and owner of every tracked file, including hidden paths. Compare
that inventory with the working tree so local edits survive. Protect third-party sources
and generated files. If generated output needs to change, edit the generator. Preserve
historical results and frozen protocols.

## Where files belong

Follow language conventions and the project's build and packaging rules. The root is for
files a tool or reader expects there. Group source by the behavior it implements, keeping
private headers out of the installed set. An optional integration belongs with its host
assets and setup instructions.

Ship examples that use the public API. Keep fixtures with tests and contributor tools out
of production packages.

For a small project prefer one root README with setup and usage. Consolidate duplicate
procedures at their owner and repair links. Extend the contributor guide for development
and the project instruction file for agent rules. Preserve security reporting procedures.
Add a document only when the existing guide cannot serve its audience. Independent
distributions or tool-required paths may need local instructions. A directory alone never
justifies a guide. Avoid creating reports as a side effect of maintenance.

The evaluation code belongs with its protocol and provenance. Distinguish tracked reports
from raw data and keep disposable output and release archives outside maintained source.

## When a move helps

Leave discoverable files in place. A public path change needs an agreed migration. Avoid
empty categories. Combine fragments maintained and shipped together when this helps
navigation. Separate packages with different consumers or release cycles. Preserve platform
differences and independent experimental controls.

Before deleting a file, check how discovery and generated lists include it. Look for indirect
use in packaging rules and external entry points. Flag uncertain ownership for review.

## Follow the changed paths

Keep each move with the references and packaging changes it requires.
With user or project commit permission, preserve user edits and review both diffs in full.
Commit each unit locally with tests and docs. Confirm it before starting independent work.
Use imperative sentence case within 72 Unicode code points without prefixes or final
punctuation. Respect test timing and check the introduced range in final verification.

Trace each move through imports, includes, build scripts, package and test discovery, CI
workflows, documentation links and asset references. Check the spelling and case of runtime
paths against the installation destinations. During final verification, exercise discovery
and run a consumer against a clean installation where relevant. Account for every move or
deletion and report any unresolved path.
