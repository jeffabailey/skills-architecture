# GitHub issue source

Read this when the report comes from a GitHub issue: a URL, a number, or an issue that auto-discover picked.

## Pin the repository (Step 1)

Pin down the repository first, because every later `gh` call must hit the same issue. A URL can point at a repo other than the one in the current directory, and a bare number resolves against the cwd's remote, which is wrong in that case.

- **URL** `https://github.com/<owner>/<repo>/issues/<n>`: take `<owner>/<repo>` and `<n>` from the path.
- **Number** (`17` or `#17`): strip the `#`, then get the repo with `gh repo view --json nameWithOwner -q .nameWithOwner`.
- **Auto-discover**: the `gh repo view` output from that step is the `<owner>/<repo>`.

```bash
gh issue view <n> -R <owner>/<repo> --json title,body,state,labels,number,createdAt
```

Use the same `<n> -R <owner>/<repo>` pair for every `gh` call in Step 6. If `<owner>/<repo>` is not this checkout's remote (`git remote -v`), say so before going further: the edits will land in this checkout, so make sure that is what the user wants.

If the issue is already closed, tell the user and stop.

## Comment and close (Step 6)

Comment on the issue with the Step 5 summary:

```bash
gh issue comment <n> -R <owner>/<repo> --body "$(cat <<'EOF'
## Fitness Report — Changes Applied

[summary from Step 5]

### Still open
[each deferred item, with its follow-up issue link, or "not tracked elsewhere"]
EOF
)"
```

Handle deferred items the way the user chose at the triage. If they asked for follow-up issues, open one per item before closing (`gh issue create -R <owner>/<repo> --title "<item>" --body "From #<n>: <reason deferred>"`) and link them in the comment.

When the close gate in SKILL.md Step 6 is met:

```bash
gh issue close <n> -R <owner>/<repo> --reason completed
```
