# Reading contrast.py output

Read this before turning `contrast.py css` rows into findings (workflow step 5).

What the script does: it reads CSS files, plus template and HTML files for inline `<style>` blocks. It reports each theme (base/light, dark, others it finds) separately, merges theme overrides per selector, checks text at 4.5:1 and borders/outlines at 3:1, and flags `outline: none`. `--fails-only` still prints unresolved rows and a per-theme count, because an unchecked pair is not a pass.

How to read each row:

- **`UNRES`**: the script could not resolve a value (gradient, `currentColor`, `color-mix()`). Check it by hand or leave it out; list it as "not verified" in the Contrast Table.
- **`(page)`**: the row assumes the element sits on the page background. When a rule repaints part of the page (a `.list` or card background), add `--pair` rows for the tokens drawn on it.
- **`text?`**: a token that may never be used as text. Confirm in the markup.
- **Non-text checks** (focus backgrounds, icons): add `:3` to a `--pair` to check at 3:1.
- **Unconfirmed usage**: when the markup or theme that would confirm a row is missing, report it only if the token's role is clear from its name or a comment, say in the finding that usage was not verified, and keep confidence at 7.
- **Colors in markup** (inline styles, utility classes): resolve the hex values and use `contrast.py pair`.

Quote the ratio the script printed.
