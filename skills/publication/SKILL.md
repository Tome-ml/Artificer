---
name: publication
description: "Write or edit technical documentation, research reports, model cards, or release notes from supplied evidence. Use for finished text; finding original sources or verifying an unsettled claim requires separate investigation."
---

# Publication

Put the finding or action first. Match the audience, requested format, and length, defining terms the reader needs.

## Evidence and scope

Support claims that affect the conclusion with observations, calculations, runs, or sources. Label synthetic examples and planned work; never invent results or citations. For research, identify the comparison and number of independent cases, with units, uncertainty, and the main limitation. Say whether observations came from simulations or people.

For documentation, give the shortest working example, expected output, and recovery from a likely failure. Mark untested commands. For a model card, describe intended use, training data, failure cases, and runtime needs. Preserve code, commands, paths, and link targets unless changing them is part of the request.

## Reproduction and release

Record the relevant versions, settings, and random seeds needed to repeat the work. A research or code release needs a source revision or content hash, environment setup, reproducible input, run/evaluation commands, raw results or a retrieval path, and artifact checksums. State the data, code, and model licenses separately when they differ. Verify redistribution permission and exclude proprietary files, personal data, credentials, and local paths; provide acquisition or synthetic-fixture instructions instead.

Test the smallest documented example from a clean directory when possible. Build archives from the same source snapshot and inspect their contents. Identify omitted artifacts and unrun reproduction steps. A successful reproduction claim requires an actual run.

Return finished copy with unresolved source questions separate. Check numbers against their sources, including chart labels. Remove repeated explanations and unsupported promotion. Publish externally only when explicitly requested.

A model evaluated on one machine for one day can report that result and its conditions. A claim of fleet-wide reliability needs evidence beyond that sample.
