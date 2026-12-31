---
name: release
description: "Choose the next version from changes since publication. Assess whether a distribution is ready for review."
---

# Release

Check CI triggers before taking action. A push alone may publish a release. Keep preparation
local. If user instructions or project policy authorize commits, review both diffs and
commit each complete change with its tests and docs before starting independent work.
Stage only owned changes and inspect the full staged diff. Confirm each commit and preserve
user edits. Continue under that permission without advancing the test schedule. Check the
whole introduced history in final verification. Use imperative sentence case within 72 Unicode
code points without prefixes or terminal punctuation. Obtain separate authority for pushes,
tags, publication, deployment or history changes.

## Find the baseline

Identify the product and release line. Match the last published artifact to its source
revision using release records or registry evidence. Check drafts and tag targets separately.
A local tag alone cannot confirm publication. In a shallow checkout or with missing tags,
look for the published revision in independent records. If history or remote metadata is
unavailable, give a conditional assessment and name the missing evidence. Never overwrite
an existing release or reuse a conflicting tag.

Trace the version through the build. Look for the owning manifest, for example `plugin.json`,
`pyproject.toml`, `package.json` or `Cargo.toml`. Check dynamic fields and workspace inheritance.
Does CMake declare a product version or read it from another file? Resolve discrepancies from
the build and documented policy. If ownership is genuinely unclear, flag the conflict before
editing. Preserve established schemes, including those outside semantic versioning.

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

README edits, tests and developer tooling usually need no release. A compatible repair to
installation instructions or a packaged example can merit redistribution as a patch. Judge
distributed agent instructions by the behavior they change. A new skill capability warrants
a minor release even if the diff is entirely Markdown. Include accompanying docs with the
feature. Check a corrected compatibility promise against actual support.

Inspect defaults and error behavior even when callers compile. Trace state transitions
through saved data. Check protocol and binary compatibility with real clients. Investigate
a compatible alternative before proposing a break.
Explain migration and rollback. Escalate unresolved breaks to the maintainer.

Calculate once from publication. Several fixes after 0.4.2 still yield 0.4.3. Leave a
prepared 0.4.3 alone on reassessment. If it gains a feature, select 0.5.0. Never reserve
patches. Decide which defects justify immediate redistribution and which can wait. Compare
numeric components without a decimal ceiling. 0.3.9 becomes 0.3.10 for a fix and 0.9.7
becomes 0.10.0 for a feature. A prerelease sorts below the corresponding final version.
Compare numeric prerelease fields numerically. Ignore build metadata for precedence. Check
channel policy before promoting a candidate.

## Is the milestone ready?

Assess readiness independently. Compare acceptance criteria with observed regression and
host results, installation evidence and accurate documentation. Identify blocking defects,
including unfinished features, and the smallest work needed to resolve each. Check consumers
against their actual pins and supported formats. Report unavailable downstream checks.
Inspect other repositories read-only unless separately authorized. A dependency update or
coordinated release needs a concrete compatibility reason.

Recommend 1.0 when the maintainer can support the public contract and the evidence covers
upgrades and failure behavior. Separate experimental features explicitly. If support is
uncertain, recommend continued stabilization. Neither elapsed time nor a particular minor
number determines readiness. First stable release and consequential breaks need approval.

Update the authority and applicable mirrors together. Derive runtime reporting and artifact
names where possible. Check current badges, instructions and release automation. Preserve
historical records and independent dependency versions. Rerunning synchronization should
leave the tree unchanged. Prepare user notes from actual outcomes in the existing release
mechanism or review response. Explain upgrade steps and unverified behavior. Keep a distinct
preparation commit when warranted, such as `Prepare release 0.4.0`.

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
