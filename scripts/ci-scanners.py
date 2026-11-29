#!/usr/bin/env python3
"""Run the installed CI and container scanners on a review target, as rule and file:line.

Usage:
    python3 ci-scanners.py TARGET [--all] [--timeout SECONDS]

TARGET is a repository, a directory such as .github, or one file. Companion of
ci-facts.py, which prints the line-pattern facts; this prints scanner evidence.

Runs the scanners on PATH: gitleaks with --redact; zizmor, else actionlint, on
workflows; osv-scanner, else pip-audit, on the repository or requirements files;
npm audit when a package-lock.json exists. It installs nothing and prints no
values. Rows are evidence, not a verdict: open the cited line before it becomes
a finding.

Lists stop at 15 rows; --all prints every row. Exit 0 with a report, 2 for a bad
target. Works on Windows, macOS, and Linux. Requires Python 3.10+. Standard library only.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CAP = 15
SKIP_DIRS = {
    ".git", "node_modules", ".venv", "venv", "__pycache__", "vendor",
    "dist", "build", "target", ".tox", ".mypy_cache", ".pytest_cache",
}
CI_DIRS = {".github", ".forgejo", ".gitea"}


# ---------- discovery (the inputs the scanners read) ----------

def repo_root(start: Path) -> Path:
    """Nearest ancestor holding .git, so rows read as repository paths."""
    for parent in [start, *start.parents]:
        if (parent / ".git").exists():
            return parent
    return start


def discover(target: Path) -> dict[str, list[Path]]:
    found: dict[str, list[Path]] = {"workflow": [], "requirements": []}
    if target.is_file():
        if target.suffix.lower() in (".yml", ".yaml"):
            found["workflow"].append(target)
        elif re.match(r"^requirements[\w.-]*\.txt$", target.name.lower()):
            found["requirements"].append(target)
        return found
    for dirpath, dirnames, filenames in os.walk(target):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            path = Path(dirpath) / name
            lower = name.lower()
            if lower.endswith((".yml", ".yaml")) and path.parent.name == "workflows" \
                    and path.parent.parent.name in CI_DIRS:
                found["workflow"].append(path)
            elif re.match(r"^requirements[\w.-]*\.txt$", lower):
                found["requirements"].append(path)
    return found


# ---------- scanners ----------

def run(command: list[str], timeout: int, cwd: Path | None = None):
    try:
        done = subprocess.run(
            command, capture_output=True, text=True, timeout=timeout, cwd=cwd,
            stdin=subprocess.DEVNULL,
        )
    except subprocess.TimeoutExpired:
        return "timeout"
    except OSError:
        return "failed"
    return done


def sarif_rows(text: str) -> list[tuple[str, int, str]] | None:
    """(file, line, rule) from SARIF; None when the text is not SARIF."""
    try:
        runs = json.loads(text)["runs"]
        rows = set()
        for item in runs:
            for result in item.get("results") or []:
                rule = str(result.get("ruleId", "?"))
                locations = result.get("locations") or [{}]
                physical = locations[0].get("physicalLocation", {})
                uri = physical.get("artifactLocation", {}).get("uri", "?")
                line = physical.get("region", {}).get("startLine", 0)
                rows.add((str(uri).removeprefix("file://"), int(line or 0), rule))
        return sorted(rows)
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


def problem(done, timeout: int) -> str:
    if done == "timeout":
        return f"timed out after {timeout}s; run it by hand"
    if done == "failed":
        return "could not start"
    return f"output not parsed (exit {done.returncode}); run it by hand"


def scan_gitleaks(target: Path, timeout: int):
    source = target if target.is_dir() else target.parent
    with tempfile.TemporaryDirectory() as scratch:
        report = Path(scratch) / "gitleaks.sarif"
        command = [
            "gitleaks", "detect", "--no-banner", "--redact", "--exit-code", "0",
            "-s", str(source), "--report-format", "sarif", "--report-path", str(report),
        ]
        if not (repo_root(source.resolve()) / ".git").exists():
            command.append("--no-git")
        done = run(command, timeout)
        rows = None
        if not isinstance(done, str) and report.is_file():
            rows = sarif_rows(report.read_text(encoding="utf-8", errors="replace"))
    return rows if rows is not None else problem(done, timeout)


def scan_zizmor(files: list[Path], timeout: int):
    done = run(["zizmor", "--format", "sarif", *map(str, files)], timeout)
    rows = None if isinstance(done, str) else sarif_rows(done.stdout)
    return rows if rows is not None else problem(done, timeout)


def scan_actionlint(files: list[Path], timeout: int):
    done = run(["actionlint", "-format", "{{json .}}", *map(str, files)], timeout)
    if isinstance(done, str):
        return problem(done, timeout)
    try:
        return sorted(
            (str(item["filepath"]), int(item["line"]), str(item.get("kind", "?")))
            for item in json.loads(done.stdout or "[]")
        )
    except (ValueError, KeyError, TypeError):
        return problem(done, timeout)


def scan_osv(target: Path, timeout: int):
    done = run(["osv-scanner", "--format", "sarif", "-r", str(target)], timeout)
    rows = None if isinstance(done, str) else sarif_rows(done.stdout)
    return rows if rows is not None else problem(done, timeout)


def scan_pip_audit(files: list[Path], timeout: int):
    rows = set()
    for path in files[:3]:
        done = run(
            ["pip-audit", "-r", str(path), "-f", "json", "--progress-spinner", "off"],
            timeout,
        )
        if isinstance(done, str):
            return problem(done, timeout)
        try:
            data = json.loads(done.stdout)
            packages = data["dependencies"] if isinstance(data, dict) else data
            for package in packages:
                for vuln in package.get("vulns") or []:
                    label = f"{vuln['id']} {package['name']} {package.get('version', '?')}"
                    rows.add((str(path), 0, label))
        except (ValueError, KeyError, TypeError):
            return problem(done, timeout)
    return sorted(rows)


def scan_npm(target: Path, timeout: int):
    done = run(["npm", "audit", "--omit=dev", "--json"], timeout, cwd=target)
    if isinstance(done, str):
        return problem(done, timeout)
    try:
        counts = json.loads(done.stdout)["metadata"]["vulnerabilities"]
        levels = ("critical", "high", "moderate", "low")
        return "packages by severity: " + ", ".join(
            f"{level} {int(counts.get(level, 0))}" for level in levels
        )
    except (ValueError, KeyError, TypeError):
        return problem(done, timeout)


def plan_scanners(target: Path, found: dict) -> tuple[list, list[str], list[str]]:
    """(jobs to run, tools not installed, tools with nothing to scan)."""
    jobs, missing, idle = [], [], []
    have = {tool: shutil.which(tool) is not None for tool in (
        "gitleaks", "zizmor", "actionlint", "osv-scanner", "pip-audit", "npm",
    )}
    if have["gitleaks"]:
        jobs.append(("gitleaks", scan_gitleaks, target))
    else:
        missing.append("gitleaks")

    workflows = found["workflow"]
    linter = "zizmor" if have["zizmor"] else "actionlint" if have["actionlint"] else None
    if linter is None:
        missing.append("zizmor/actionlint")
    elif not workflows:
        idle.append(linter)
    else:
        scan = scan_zizmor if linter == "zizmor" else scan_actionlint
        jobs.append((linter, scan, workflows))

    if have["osv-scanner"]:
        jobs.append(("osv-scanner", scan_osv, target if target.is_dir() else target.parent))
    elif have["pip-audit"]:
        if found["requirements"]:
            jobs.append(("pip-audit", scan_pip_audit, found["requirements"]))
        else:
            idle.append("pip-audit")
    else:
        missing.append("osv-scanner/pip-audit")

    if target.is_dir() and (target / "package-lock.json").is_file():
        if have["npm"]:
            jobs.append(("npm audit", scan_npm, target))
        else:
            missing.append("npm")
    return jobs, missing, idle


# ---------- report ----------

class Report:
    def __init__(self, show_all: bool):
        self.lines: list[str] = []
        self.show_all = show_all

    def add(self, text: str) -> None:
        self.lines.append(text)

    def listing(self, title: str, rows: list[str]) -> None:
        self.add(f"{title}: {len(rows)}")
        shown = rows if self.show_all else rows[:CAP]
        for row in shown:
            self.add(f"  {row}")
        if len(rows) > len(shown):
            self.add(f"  ... and {len(rows) - len(shown)} more (--all)")


def report_scanners(report: Report, target: Path, found: dict, timeout: int, rel) -> None:
    jobs, missing, idle = plan_scanners(target, found)
    report.add("== scanners (evidence, not a verdict)")
    with ThreadPoolExecutor(max_workers=max(1, len(jobs))) as pool:
        futures = [(name, pool.submit(scan, arg, timeout)) for name, scan, arg in jobs]
        results = [(name, future.result()) for name, future in futures]
    for name, result in results:
        if isinstance(result, str):
            report.add(f"{name}: {result}")
        else:
            report.listing(
                f"{name} findings",
                sorted(f"{rel(path)}:{line} {rule}" if line else f"{rel(path)} {rule}"
                       for path, line, rule in result),
            )
    if idle:
        report.add(f"nothing to scan: {', '.join(idle)}")
    if missing:
        report.add(f"not installed: {', '.join(missing)}")
    if not jobs:
        report.add("ran: none")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("target")
    parser.add_argument("--all", action="store_true", help="print every row")
    parser.add_argument("--timeout", type=int, default=90, help="seconds per scanner")
    args = parser.parse_args(argv)

    target = Path(args.target)
    if not target.exists():
        print(f"ci-scanners: no such path: {args.target}", file=sys.stderr)
        return 2
    target = target.resolve()
    root = repo_root(target if target.is_dir() else target.parent)

    def rel(path: Path | str) -> str:
        path = Path(path)
        if not path.is_absolute():
            return path.as_posix()
        try:
            return path.resolve().relative_to(root).as_posix()
        except ValueError:
            return path.as_posix()

    report = Report(args.all)
    report.add("ci-scanners: rule and location only, never values")
    found = discover(target)
    report_scanners(report, target, found, args.timeout, rel)
    print("\n".join(report.lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
