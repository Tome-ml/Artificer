---
name: comments
description: "Edit source comments and API docstrings to explain hidden constraints and remove narration without changing behavior."
---

# Comments

Silently isolate the requested commentary changes from background.
Merge only clear duplicates. Keep concise or uncertain wording, full scope, exact details,
acceptance criteria, output format, permissions and test timing. Apply corrections in context.

Read the surrounding code and contract. What might a maintainer reasonably get wrong
without this explanation? Keep that information close to the decision. If the code and
nearby tests already convey it, omit the comment. Never guess at intent.

| Original | Edit | Why |
| --- | --- | --- |
| `return total  # Return the total` | `return total` | The expression is sufficient. |
| `// The host borrows this buffer until the next tick` | Keep as written | Early reuse could invalidate a live view. |

Preserve correct explanations of ordering, resource lifetime, numerical assumptions and
non-obvious failures. Keep supported workarounds and measured tradeoffs. A useful issue
reference or TODO can explain when a constraint expires. Leave sound wording alone.

Correct obsolete claims. Remove declaration summaries that repeat names, duplicated
instructions and change diaries. Cut decorative banners and prompt references. For new
short comments use an initial capital and omit final punctuation where conventions allow.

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

Keep attribution. Review prose notices in context. Repeating cleanup against the same
source should leave no diff.

Keep the explanation with the behavior it protects when both are changing.
With user or project commit permission, preserve user edits and review both diffs in full.
Commit each unit locally with tests and docs. Confirm it before starting independent work.
Use imperative sentence case within 72 Unicode code points without prefixes or final
punctuation. Respect test timing and check the introduced range in final verification.

Leave executable code intact for a comment-only request. When code changes are in scope,
a clearer local name may make an explanation unnecessary. Review the diff for lost meaning
and verify affected tools and documentation output during final verification.
