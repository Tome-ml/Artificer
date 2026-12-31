---
name: organization
description: "Choose where files belong or reorganize a repository while preserving published paths and resource discovery."
---

# Organization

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

Keep fixtures with the tests that use them. Runnable examples should use the public API.
Exclude contributor scripts and build tools from shipped code. Link from the introduction
to the maintained document for each topic.

Keep setup for users in the README. Separate contributor instructions when development
needs its own setup. Put agent rules in the project's instruction file and keep reporting
procedures in the security policy. Extend an existing guide before adding a documentation
tree. Give each procedure a single maintained home.

The evaluation code belongs with its protocol and provenance. Distinguish tracked reports
from raw data and keep disposable output and release archives outside maintained source.

## When a move helps

A public path or a discovery rule can be reason enough to leave a file where it is. A skill
installed as a unit may need a directory of its own. Avoid empty categories and directories
created for symmetry.

If consumers consistently look elsewhere, a move may help. If the name obscures the purpose,
a rename may suffice. Either change to a published path requires an agreed migration.

Combine fragments maintained and shipped together. Separate responsibilities when they have
different consumers or release cycles. File length alone tells you little about either.
Preserve independent references and experimental controls. Keep platform implementations
separate where their differences matter.

Before deleting a file, check how discovery and generated lists include it. Look for indirect
use in packaging rules and external entry points. Flag uncertain ownership for review.

## Follow the changed paths

Trace each move through imports, includes, build scripts, package and test discovery, CI
workflows, documentation links and asset references. Check the spelling and case of runtime
paths against the installation destinations. During final verification, exercise discovery
and run a consumer against a clean installation where relevant. Account for every move or
deletion and report any unresolved path.
