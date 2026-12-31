---
name: publication
description: "Write or edit technical documentation and user messages. Turn established findings into research reports or release notes."
---

# Publication

Start with what the reader needs to do or decide. In a research report, lead with the finding
and the limit that most affects its interpretation. Use the product's terminology and define
unfamiliar terms once.

## Where the details belong

The README should cover installation and the shortest useful example with its expected result.
Link to the contributor guide for development setup and checks. Host requirements and lifecycle
details belong alongside troubleshooting in the integration guide.

Document the API from the caller's perspective. Include units and side effects, especially
what happens on failure. An error message should give the reader a way forward. For example,
"The log has no timestamps. Enable event timing and record another run to measure delays."

Release notes should explain what changes for users and whether they need to take action.
For a model card, relate intended use to the training data. Describe known failures and what
the model needs at runtime.

## Evidence and reproduction

Report the comparison in the original units. How many independent observations support it,
and how uncertain is the estimate? Label simulated data explicitly and keep planned analyses
separate from results.

Check calculations and chart labels against the underlying data. A claim should survive a
reread of its cited source, including any qualifications. Lower prediction error alone cannot
tell you how much time operators saved. Omit unsupported claims and never invent findings
or citations.

Document data provenance and reproduction commands with the methods. Specify the source and
data revisions. A reader also needs the environment settings and random seeds. Link to results
or checksums. Before sharing, remove private details and check permissions for each artifact.
Code and model weights may have different licenses from the data.

## Editing

When editing formulaic AI prose, replace sales claims and artificial contrasts with specific
facts. Cut empty introductions and conclusions that repeat the opening. Use headings and
emphasis for navigation.

Check for rhetorical triads across sentences as well as within lists. If an item adds only
rhythm, cut it. If one action depends on another, explain the dependency. Keep complete
technical enumerations. Read any prose checker's findings in context. A repeated structure
can express a required distinction.

During final verification, check paths and links. Run examples in a clean environment before
calling them verified. Label untested steps and list missing sources or release inputs apart
from the finished copy. Publish only with authorization.
