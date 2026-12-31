---
name: publication
description: "Write or edit technical documentation and user messages. Turn established findings into research reports or release notes."
---

# Publication

Silently isolate the audience and deliverable from background.
Merge only clear duplicates. Keep concise or uncertain wording, full scope, exact details,
acceptance criteria, output format, permissions and test timing. Apply corrections in context.

Lead with the reader's decision. For a finding, include the limitation that most affects
its interpretation. Reuse the author's technical terms and define unfamiliar ones once.

## Maintain the right document

Follow the affected user path. Check claims against supported behavior. Flag product defects
instead of silently changing a promise. Correct stale passages alongside the change. For a
full review, include shipped examples and agent guidance. Keep each procedure with its owner.
Extend the existing guide unless a separate audience cannot use it.

Open the README with the product's purpose. Keep navigation short and preserve branding.
Check version links and the workflow and branch behind CI badges. Show a public example
with prerequisites, expected output and recovery from a likely error. Test each relevant
shell on its platform. Link development setup from the contributor guide.

Describe API units and side effects, especially on failure. Give a remedy where possible.
"The log has no timestamps. Enable event timing and record another run to measure delays."

Release notes explain user impact and required actions. Identify compatibility limits and
distinguish shipped behavior from plans. For a model card, relate intended use to training
data and explain known failures and runtime requirements.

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

For a style edit, preserve the writer's voice and level of certainty. Keep natural passages
intact. Fix the smallest passage causing confusion. Respect a request for a full rewrite.
Never invent an experience or opinion to supply personality.

Cut unsupported praise and empty transitions. Combine mechanical fragments where the
relationship matters. Remove headings and conclusions that only repeat the point. Replace
artificial contrasts with the actual distinction. Avoid forced synonyms. Read across
sentences for rhetorical triads. Keep necessary enumerations and purposeful repetition.
Judge checker notices in context. Stop once the problem is resolved.

Compare the edit with the original for dates, deadlines, figures, exceptions, citations and
qualifications. Preserve who did what and when. An attempt may fail. A correlation does not
establish cause. Keep estimates separate from measurements and flag disputed facts outside
a style-only edit. Preserve direct quotes and historical records.

Keep each correction with its affected examples. Leave Git alone for returned copy.
With user or project commit permission, preserve user edits and review both diffs in full.
Commit each unit locally with tests and docs. Confirm it before starting independent work.
Use imperative sentence case within 72 Unicode code points without prefixes or final
punctuation. Respect test timing and check the introduced range in final verification.

During final verification, check paths and links. Run examples in a clean environment before
calling them verified. Label untested steps and list missing sources or release inputs apart
from the finished copy. Publish only with authorization.
