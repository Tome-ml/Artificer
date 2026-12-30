---
name: release
description: "Decide whether a version change is due and prepare a distribution for review. Verify the artifacts and upgrade path before publication."
---

# Release

Compare the package metadata with the previous release. Trace the version from its source
through the build to installers and tags. Before taking any action, check CI triggers.
A push alone may publish a release.

## Does the version need to change?

Follow the project's policy. Documentation edits and internal maintenance can often wait for
the next distribution. For a stable API under semantic versioning, a compatible fix warrants
a patch release and a compatible feature warrants a minor release. Breaking changes require a
major release. Check pre-1.0 and prerelease rules separately.

Look beyond signatures. A new default can change behavior even if callers still compile.
Check saved data and binary compatibility. Flag any break that lacks approval or a migration
path.

Update the authoritative version and its consumers together. Derive filenames and tags from
it where possible. Reconcile dependency pins and lockfiles with the build profiles and
supported targets. In the existing changelog or release workflow, cover changes users will
notice, including known limitations. Give upgrade or rollback instructions where necessary.
If a commit subject is requested and local style permits, use a short imperative sentence
without terminal punctuation.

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
limitations. Keep preparation local unless explicitly authorized to commit, push, tag, publish,
deploy or trigger an external release. Never overwrite a published release.
