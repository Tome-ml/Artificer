---
name: release
description: "Choose the next version from changes since publication. Assess whether a distribution is ready for review."
---

# Release

Silently isolate the version decision and authorized actions from background.
Merge only clear duplicates. Keep concise or uncertain wording, full scope, exact details,
acceptance criteria, output format, permissions and test timing. Apply corrections in context.

Check CI triggers before taking action. A push alone may publish a release. Keep preparation
local. If user instructions or project policy authorize commits, review both diffs and
commit each complete change with its tests and docs before starting independent work.
Stage only owned changes and inspect the full staged diff. Confirm each commit and preserve
user edits. Continue under that permission without advancing the test schedule. Check the
whole introduced history in final verification. Use imperative sentence case within 72 Unicode
code points without prefixes or terminal punctuation. Obtain separate authority for pushes,
tags, publication, deployment or history changes.

## Find the baseline

Identify the product and release line. Match the latest published final artifact to its
source revision through release or registry records. Check the tag target and drafts,
including access to private drafts. Local tags and supplied versions are leads. State
which evidence you independently confirmed. Reconcile conflicting records before editing.
When blocked, give a conditional decision and identify the missing evidence. Never overwrite
a release or reuse a conflicting tag.

Trace the version from the built product back to its owner. Check workspace inheritance,
dynamic fields and build scripts. Resolve conflicting declarations against project policy
or flag ambiguous ownership. Preserve schemes outside semantic versioning.

## Does the version need to change?

Review the aggregate diff and resulting distribution, including uncommitted work in scope.
Explain the highest consumer impact still present. Paths and commit statistics cannot
establish compatibility. Follow local policy, using these semantic versioning defaults.

| Effect | Before 1.0 | Stable |
| --- | --- | --- |
| Editorial or internal change without consumer impact | No release | No release |
| Compatible correction or stabilization | Patch | Patch |
| New supported capability without a break | Minor | Minor |
| Intentional incompatible contract change | Minor with migration review | Major |

A contributor-only change can leave the version untouched. A repair to a shipped example
may warrant a patch. Evaluate distributed instructions by behavior. A new supported skill
capability merits a minor release even if only Markdown changed.

Test compatibility against actual clients. Check defaults and errors as well as persisted
state, wire formats and binary interfaces. Prefer a compatible path. Explain migration and
rollback. Escalate unresolved breaks.

Compute from publication once. After 0.4.2, any number of compatible repairs gives 0.4.3.
Reassessing that preparation leaves it alone. A new feature supersedes it with 0.5.0.
Compare fields numerically without decimal ceilings. Prereleases precede the matching final
version. Compare numeric prerelease fields numerically and ignore build metadata for
precedence. Check channel policy before promotion.

## Is the milestone ready?

Assess readiness separately. Compare milestone criteria with observed installation and
upgrade results, host checks, regression evidence and current documentation. Report blockers
and unavailable downstream checks. Inspect consumers read-only. Coordinated releases need
a concrete compatibility reason.

Recommend 1.0 only for a supportable contract with evidence covering failures and upgrades.
Exclude experiments explicitly. First stable release and consequential breaks need approval.

Update the authority and applicable mirrors together. Derive runtime reporting and artifact
names where possible. Check current badges, instructions and release automation. Preserve
historical records and independent dependency versions. Rerunning synchronization should
leave the tree unchanged. Prepare user notes from actual outcomes in the existing release
mechanism or review response. Explain upgrade steps and unverified behavior. Keep version
preparation in a distinct commit when authorized.

## Verify the distribution locally

During final verification, run the project's release checks. Build twice from an unchanged
snapshot with the same tools and settings in separate output directories. Compare bytes.
If they differ, check timestamps, file order, modes and embedded paths.

Check the contents against the intended distribution, including filenames and versions.
The package must include required licenses and notices. Exclude development files along with
private data and local settings. Verify checksums computed from the exact files to be shipped.

Install outside the source tree in a clean environment and run a minimal consumer. Where
relevant, test an upgrade from an earlier supported version with representative saved data.

Report readiness with the artifact paths and checksums, noting actual results and outstanding
limitations. Include the published baseline and current version with evidence for the
recommendation. Publication remains the maintainer's decision.
