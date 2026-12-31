---
name: publication
description: "Write or edit technical documentation and user messages. Turn established findings into research reports or release notes."
---

# Publication

Start with what the reader needs to do or decide. In a research report, lead with the finding
and the limit that most affects its interpretation. Use the product's terminology and define
unfamiliar terms once.

## Maintain the product description

For each change, follow the affected user path through current documentation. Compare
claims with supported behavior. Resolve discrepancies against the contract and flag defects
in the product. Correct stale instructions in the same change. Preserve accurate passages,
historical records and quotes. For a full review, include shipped examples and agent guidance.

Open the README with what the product does and how it helps its intended reader. Establish
supported capabilities before a demonstration. Put installation where the audience needs
it. A library might show a call first. A player needs the supported build before setup.
Keep navigation short. Follow existing branding. Prefer a centered logo at its natural
aspect ratio and restrained flat-square badges. Link the latest published version and
check the workflow filename and branch behind any CI badge.

Show a real task using a public interface. Include prerequisites and the expected result.
Identify placeholders and a way to recover from likely errors. Check relevant shells on
their own platforms. Link to the contributor guide for development setup. Keep host
requirements and lifecycle details with integration troubleshooting.

Document the API from the caller's perspective. Include units and side effects, especially
what happens on failure. An error message should give the reader a way forward. For example,
"The log has no timestamps. Enable event timing and record another run to measure delays."

Release notes should explain what changes for users and whether they need to take action.
Group related outcomes. Check the distributed result and distinguish it from planned work.
Include compatibility limits without copying the commit log.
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
emphasis for navigation. Prefer active verbs and sentence case headings. Avoid dramatic
dashes and mechanical introductions with colons. Keep punctuation required by technical syntax.

Check for rhetorical triads across sentences as well as within lists. If an item adds only
rhythm, cut it. If one action depends on another, explain the dependency. Keep complete
technical enumerations. Read any prose checker's findings in context. A repeated structure
can express a required distinction.

During final verification, check paths and links. Run examples in a clean environment before
calling them verified. Label untested steps and list missing sources or release inputs apart
from the finished copy. Publish only with authorization.
