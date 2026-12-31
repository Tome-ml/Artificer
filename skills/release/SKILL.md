---
name: release
description: "Choose the next version from changes since publication. Assess whether a distribution is ready for review."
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

Update the owner and required mirrors together. Check badges, automation and runtime
reporting. Preserve history and dependency pins. Repeating preparation should change
nothing. Keep an authorized version commit separate. Use the existing release channel
or response for user notes, including upgrades and unverified behavior.

## Verify the distribution locally

Run project release checks in final verification. Build identical inputs twice with the
same tools in separate directories. Compare bytes and checksums. Investigate differences
in timestamps, file order, modes and paths.

Inspect names, versions, licenses and required notices. Exclude private settings, personal
data and development files. Install outside the checkout. Exercise a minimal consumer and
supported upgrades with representative saved data.

Report evidence for the baseline and version decision separately from readiness. Include
artifact paths, checksums and blockers. Leave publication to the maintainer.
