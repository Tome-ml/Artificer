---
name: release
description: "Assess release impact automatically during implementation in versioned projects. Apply warranted local version changes when authorized and verify the distribution."
---

# Release

For implementation, assess the whole pending release before final verification even
when the request mentions only a fix or feature. Leave intentionally unversioned projects
alone. A review or recommendation alone permits no edits.
Silently merge only clear duplicates. Preserve exact requirements and later corrections,
including output, full scope, permissions and test timing.

Use explicit or standing authority from the user or applicable trusted instructions.
Installation grants none. When local preparation is authorized, apply a warranted change
without renewed approval. Inspect CI and warn if a push would publish or deploy.
Remote writes, tags, uploads, deployment and history rewrites need separate authority.

With local commit permission, preserve user edits and signing. Stage only owned changes.
Review both diffs in full and commit each unit locally with tests and docs. Confirm it
before independent work. Use imperative sentence case within 72 Unicode code points without
prefixes or final punctuation. Check the introduced range in final verification.

## Find the baseline

Identify the product and release line. Match the latest published final artifact to its
source revision through release or registry records. Check the tag target and drafts,
including access to private drafts. Local tags and supplied versions are leads. State
which evidence you independently confirmed. A failed workflow or a draft leaves the
changes pending. Reconcile conflicting records before editing. When blocked, preserve
uncertain metadata and give a conditional decision with the missing evidence. Finish
independent commits within your authority. Never overwrite a release or reuse a
conflicting tag.

Trace the version from the built product back to its owner. Check workspace inheritance,
dynamic fields and build scripts. Resolve conflicting declarations against project policy
or flag ambiguous ownership. Preserve schemes outside semantic versioning.

## Does the version need to change?

Compare that revision with the resulting distribution. Review the net diff across all
unpublished commits and relevant working changes. Separate user work from the edits you
may stage. Treat the result as one release unless policy defines separate streams.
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

Trace dependency upgrades through supported bindings and host behavior. Check installation
and compatibility with existing data or configuration. Consider consent and protocol changes
when research participation is affected. Classify the observed product impact independently
of the dependency's version. Check public commands, defaults and error behavior.
Review wire formats and binary interfaces. Prefer a compatible path. Explain migration
and rollback. Test actual clients in final verification. Escalate unresolved breaks.

Compute from publication once. After 0.4.2, any number of compatible repairs gives 0.4.3.
Reassessing that preparation leaves it alone. A new feature supersedes it with 0.5.0.
A further repair before publication stays in 0.5.0, even after a failed release attempt.
Investigate an unexpectedly high preparation before considering a downgrade.
Compare fields numerically without decimal ceilings. Prereleases precede the matching final
version. Compare numeric prerelease fields numerically and ignore build metadata for
precedence. Check channel policy before promotion.

## Is the milestone ready?

Assess readiness separately. Compare milestone criteria with observed installation and
upgrade results, host checks, regression evidence and current documentation. Report blockers
and unavailable downstream checks. Inspect consumers read-only. Coordinated releases need
a concrete compatibility reason.

Recommend 1.0 only for a supportable contract with evidence covering failures and upgrades.
Exclude experiments explicitly. Obtain approval for the first stable release and
consequential breaks. Distinguish local version preparation from permission to ship.

## Keep versions consistent

Follow the authoritative value through build configuration and runtime reporting.
Inspect package and integration manifests, artifact names, installation examples,
automation and version-specific fixtures. Update only dependent references, including
static product badges. Keep computed values derived. Preserve dependency pins and support
minimums. Leave historical examples, compatibility data and independent protocol versions
alone. Use the project's subject convention for a separate preparation commit where
appropriate. Repeating preparation should produce no diff.

Check a dynamic badge's image URL and link offline. Leave a working badge untouched
during a version update. It can show the last publication until the new version ships.
For Shields GitHub release badges, verify the repository and latest stable destination.
Preserve the project's label and styling. Verify the CI workflow and branch.

## Prepare notes

Use the project's release channel. Maintain required changelogs and legal notices.
When published history serves readers, avoid copying it into guides or adding separate
release files. For Git-based notes, verify ancestry and include all changes since the
last stable publication through the tested revision, even across failed attempts.
Resolve gaps in history before generating notes.

For first-parent notes, follow merge order. Use specific imperative subjects or merged
pull request titles. Preserve identifiers. Group bullets under Added, Changed,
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
revision. Where supported, prefer a draft. Resume only when ownership and target match and
the generated metadata is unchanged. Compare existing uploads with the verified files by
name, size and digest. Upload only missing files. Stop on conflicts and preserve evidence
for the maintainer. Recheck the complete asset set and release history before publication.
Reject superseded runs. Confirm the public revision and files afterward.
