---
name: release
description: "Choose the next version from changes since publication. Check version references and prepare verified releases."
---

# Release

Distinguish a version decision from authorized release preparation.
Silently merge only clear duplicates. Preserve exact requirements and later corrections,
including output, full scope, permissions and test timing.

Inspect CI triggers. A push can publish. Keep preparation local. Remote actions, tags
and history rewrites need separate authority.

With user or project commit permission, preserve user edits. Stage only owned changes.
Review both diffs in full and commit each unit locally with tests and docs. Confirm it
before independent work. Use imperative sentence case within 72 Unicode code points without
prefixes or final punctuation. Check the introduced range in final verification.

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

## Keep versions consistent

Trace the owner's value through packaging and runtime reporting. Check artifact names
against current installation examples. Inspect the README for product badges. Update
intentional static versions in the same logical change as the owner, including static
product badges. Preserve dependency pins and minimum supported versions. Leave historical
examples and test data alone. Keep authorized version preparation in a separate commit.
Repeating it should produce no diff.

Check a dynamic badge's image URL and link offline. Leave a working badge untouched
during a version update. It can show the last publication until the new version ships.
For Tome.ml prefer the repository's Shields GitHub release badge linked to its
latest stable release. Use the version label and monochrome
flat-square style. Verify the CI workflow and branch. Respect other projects' conventions.

## Prepare notes

Use the project's release channel. Maintain required changelogs and legal notices.
When published history serves readers, avoid copying it into guides or adding separate
release files. For Git-based notes, verify ancestry and include all changes since the
last stable publication through the tested revision, even across failed attempts.
Resolve gaps in history before generating notes.

For Tome.ml follow Semblance's first-parent order. Use specific imperative subjects
or merged pull request titles. Preserve identifiers. Group bullets under Added, Changed,
Fixed, Research and Breaking Changes. Omit empty sections and mechanical release work.
Keep explicit incompatibilities when removing duplicates. Explain necessary upgrades
and distinguish unverified behavior. Use the version tag as the release title.

## Verify the distribution locally

Run project release checks in final verification. Build identical inputs twice with the
same tools in separate directories. Compare bytes and checksums. Investigate differences
in timestamps, file order, modes and paths.

Inspect names, versions, licenses and required notices. Exclude private settings, personal
data and development files. Install outside the checkout. Exercise a minimal consumer and
supported upgrades with representative saved data.

Report evidence for the baseline and version decision separately from readiness. Include
artifact paths, checksums and blockers.

## Publish only with separate authority

Use the existing distribution system. Publish the exact files verified for the tested
revision. For Tome.ml prefer a draft. Resume only when ownership and target match and
the generated metadata is unchanged. Compare existing uploads with the verified files by
name, size and digest. Upload only missing files. Stop on conflicts and preserve evidence
for the maintainer. Recheck the complete asset set and release history before publication.
Reject superseded runs. Confirm the public revision and files afterward.
