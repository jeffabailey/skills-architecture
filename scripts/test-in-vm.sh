#!/usr/bin/env bash
# Run this repo's checks in the shared Lima VM (default: local-dev).
#
# The VM does not mount the checkout, so the tracked and untracked-but-not-ignored
# files are copied to a new temp directory there, checked, and removed again.
# Prints the last lines of each check and exits non-zero if one fails.
#
# Usage: scripts/test-in-vm.sh [pytest args ...]     (VM name: $LIMA_VM)
set -euo pipefail

vm="${LIMA_VM:-local-dev}"
repo="$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
command -v limactl >/dev/null || { echo "test-in-vm: limactl not found" >&2; exit 2; }
limactl shell "$vm" true 2>/dev/null || { echo "test-in-vm: VM '$vm' is not running" >&2; exit 2; }

args=""
for a in "$@"; do args="$args $(printf '%q' "$a")"; done

cd "$repo"
git ls-files -z --cached --others --exclude-standard \
  | while IFS= read -r -d '' f; do [ -e "$f" ] && printf '%s\0' "$f"; done \
  | COPYFILE_DISABLE=1 tar --no-xattrs --null -T - -cf - 2>/dev/null \
  | limactl shell "$vm" -- sh -c '
      d="$(mktemp -d "${TMPDIR:-/tmp}/skills-test.XXXXXX")" || exit 2
      trap "rm -rf \"\$d\"" EXIT
      tar -C "$d" -xf - 2>/dev/null && cd "$d" || { echo "test-in-vm: copy failed" >&2; exit 2; }
      rc=0
      run() {
        echo "== $1"; shift
        "$@" > "$d/.check-output" 2>&1 || rc=1
        tail -n 5 "$d/.check-output"
      }
      run pytest uv run --quiet pytest tests -q -p no:cacheprovider '"$args"'
      run ruff uvx --quiet ruff check .
      run structure bash tests/skill-structure-tests.sh
      exit $rc'
