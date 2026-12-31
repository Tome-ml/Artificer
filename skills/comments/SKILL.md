---
name: comments
description: "Edit source comments and API docstrings to explain hidden constraints and remove narration without changing behavior."
---

# Comments

Separate comment cleanup from permission to change code.
Silently merge only clear duplicates. Preserve exact requirements and later corrections,
including output, full scope, permissions and test timing.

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

Apply the same test to docstrings. A signature rarely needs a paraphrase. Document what
callers could miss, such as units, valid ranges, special results or partial effects on
failure. Use complete sentences. Preserve required tags and public documentation.
Check runtime help before removing text.

For a full cleanup include all maintained source, even commented-out code. Exclude
generated and vendored files. Distinguish comments from fixtures and strings. Preserve
attribution, licenses, shebangs, directives, suppressions, formatter controls and bundler
or generation markers in place. Review notices in context. Stop when another pass would
only restyle correct comments.

With user or project commit authority, review full working and staged diffs. Preserve user
edits. Commit each independent cleanup locally with tests and docs before unrelated work.
Confirm each commit. Use imperative sentence case (72 Unicode code points maximum, no
prefix or terminal punctuation). Check the range in final verification.

Leave executable code intact for a comment-only request. When code changes are in scope,
a clearer local name may make an explanation unnecessary. Review the diff for lost meaning
and verify affected tools and documentation output during final verification.
