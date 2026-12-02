# Re-review

Read this when a previous usability report exists (the user names it, or it sits at the output path).

- Read the previous report first. Walk the same top tasks so the scores are comparable.
- The report adds a "Prev" score column after Score and a "Prior Findings" table giving each earlier finding's status (Fixed, Still present, Deferred, or Not verifiable here) with one line of evidence.
- Probe the fixes for regressions: edge-case input (special characters in search, such as `c++` and `a&b`), states that should stay hidden, and links the fix added.
- Check each fix from both sides: that the problem is gone, and that whatever sits next to it still works (removing one search tag must not hide titles or excerpts).
