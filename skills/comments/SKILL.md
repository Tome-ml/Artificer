---
name: comments
description: "Edit source comments and API docstrings to explain hidden constraints and remove narration without changing behavior."
---

# Comments

Read the code without the comment. What might a maintainer miss or undo? Keep the reason for
a surprising decision next to the code it constrains. Check that reason against the relevant
contract or implementation and its tests. Never guess at the author's intent.

| Original | Edit | Why |
| --- | --- | --- |
| `return total  # Return the total` | `return total` | The expression is sufficient. |
| `// The host borrows this buffer until the next tick` | Keep as written | Early reuse could invalidate a live view. |
| `# We group this by person because otherwise frequent users would count more.` | `# Give each participant equal weight` | The sampling rule matters. |

Use the same judgment for thread requirements and numerical invariants. A compatibility
workaround deserves a comment when removing it would break a supported client.

Replace formulaic AI prose and rhetorical triads with the constraint a reader needs. A shorter
comment still has to preserve every condition that affects correctness. Cut decorative banners
and references to prompts or agents. Version control already records change history. Preserve
meaningful provenance and literal syntax. Short comments start with a capital and omit final
punctuation.

API documentation needs complete sentences. Explain what the signature leaves open, including
valid ranges, units, special return values and side effects on failure. A docstring may appear
in runtime help. Check introspection and generated documentation before changing it. Follow
project conventions and retain required tags.

A repository-wide pass covers all maintained first-party source, including commented-out code
and TODOs. Watch for strings and fixtures that resemble comments. Leave generated and vendored
files alone. These items must stay in their original positions.

- License notices, including copyright and SPDX identifiers
- Shebangs and preprocessor directives
- Linter suppressions and formatter controls
- Type-checking directives
- Bundler markers and required generated metadata

Treat automated prose findings as prompts to reread the surrounding code. Only a check
against the contract can establish whether the explanation is still true.

Leave executable code intact for a comment-only request. When code changes are in scope,
a clearer local name may make an explanation unnecessary. Review the diff for lost meaning
and verify affected tools and documentation output during final verification.
