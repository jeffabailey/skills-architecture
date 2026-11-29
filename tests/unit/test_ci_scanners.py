"""ci-scanners.py: installed scanners report rule and location only, with known answers."""

import os
import stat
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts/ci-scanners.py"
SHA = "a" * 40

WORKFLOW = f"""name: CI
on:
  push:
  pull_request_target:
    types: [opened]
permissions:
  contents: write
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: acme/deploy@main
      - uses: actions/setup-python@{SHA}
      - uses: ./local-action
      - name: Greet
        timeout-minutes: 5
        run: |
          echo "${{{{ github.event.pull_request.title }}}}"
          # uses: fake/inside-shell@v1
      - name: Safe
        env:
          TITLE: ${{{{ github.event.issue.title }}}}
        run: echo "$TITLE" "${{{{ github.sha }}}}"
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    concurrency: test
    permissions:
      contents: read
    steps:
      - name: Checkout
        uses: actions/checkout@{SHA}
        with:
          persist-credentials: false
      - run: echo ${{{{ github.head_ref }}}}
  call:
    uses: acme/shared/.github/workflows/build.yml@v1
"""

DOCKERFILE = """ARG NPM_TOKEN
FROM node:latest AS build
ENV API_KEY=abc123 \\
    NODE_ENV=production
USER node
FROM build AS assets
FROM python
ENV DB_PASSWORD hunter2
CMD ["python", "app.py"]
"""

COMPOSE = """services:
  web:
    image: nginx:latest
    ports:
      - "80:80"
  db:
    image: postgres:16.2
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "pg_isready"]
    deploy:
      resources:
        limits:
          memory: 512M
  app:
    build: .
volumes:
  data: {}
"""


def run(*args, env=None):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True, text=True, env=env,
    )


def fixture(root: Path) -> Path:
    (root / ".git").mkdir()
    workflows = root / ".github/workflows"
    workflows.mkdir(parents=True)
    (workflows / "ci.yml").write_text(WORKFLOW)
    (root / "Dockerfile").write_text(DOCKERFILE)
    (root / "docker-compose.yml").write_text(COMPOSE)
    return root


def section(output: str, title: str) -> list[str]:
    """The indented rows under the line that starts with title."""
    lines = output.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(title))
    rows = []
    for line in lines[start + 1:]:
        if not line.startswith("  "):
            break
        rows.append(line.strip())
    return rows


def test_no_scanner_installed(tmp_path):
    empty = tmp_path / "bin"
    empty.mkdir()
    root = tmp_path / "repo"
    root.mkdir()
    out = run(fixture(root), env={"PATH": str(empty)})
    assert out.returncode == 0, out.stderr
    tail = out.stdout.split("== scanners (evidence, not a verdict)\n")[1].splitlines()
    assert tail == [
        "not installed: gitleaks, zizmor/actionlint, osv-scanner/pip-audit",
        "ran: none",
    ]


def test_installed_scanners_report_rule_and_location_only(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    fixture(root)
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    sarif = (
        '{"runs":[{"results":[{"ruleId":"generic-api-key","message":{"text":"LEAKED-VALUE"},'
        '"locations":[{"physicalLocation":{"artifactLocation":{"uri":"app/settings.py"},'
        '"region":{"startLine":7}}}]}]}]}'
    )
    # A stand-in gitleaks: records its arguments and writes a SARIF report.
    gitleaks = bin_dir / "gitleaks"
    gitleaks.write_text(
        f"#!{sys.executable}\n"
        "import sys\n"
        "args = sys.argv[1:]\n"
        f"open({str(tmp_path / 'args.txt')!r}, 'w').write(' '.join(args))\n"
        f"open(args[args.index('--report-path') + 1], 'w').write({sarif!r})\n"
        "sys.exit(1)\n"
    )
    # A stand-in zizmor that prints something that is not SARIF.
    zizmor = bin_dir / "zizmor"
    zizmor.write_text(f"#!{sys.executable}\nprint('not json')\nraise SystemExit(3)\n")
    for tool in (gitleaks, zizmor):
        tool.chmod(tool.stat().st_mode | stat.S_IXUSR)

    out = run(root, env={"PATH": str(bin_dir), "HOME": os.environ.get("HOME", "")})
    assert out.returncode == 0, out.stderr
    assert section(out.stdout, "gitleaks findings: 1") == ["app/settings.py:7 generic-api-key"]
    assert "LEAKED-VALUE" not in out.stdout
    assert "zizmor: output not parsed (exit 3); run it by hand" in out.stdout
    assert "not installed: osv-scanner/pip-audit" in out.stdout
    assert "--redact" in (tmp_path / "args.txt").read_text()


