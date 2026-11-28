"""TOML config: comments are read, and the write gate never rewrites a file that has them.

Driving ports: parsing.parse_document, parsing.parse_proposal, parsing.has_comments,
write_gate.check_proposal, write_gate.save_reviewed_proposal.
"""

from __future__ import annotations

import json
from pathlib import Path

from ._loader import write_gate
from fitness_config import parsing

REPO = Path(__file__).resolve().parents[3]
FULL = (REPO / "fitness-config.toml").read_text(encoding="utf-8")
CONFIG = parsing.parse_document(FULL)[0]
# Proposals arrive as JSON on stdin. Same weights total (100), one value moved.
UNCHANGED_PROPOSAL = json.dumps(CONFIG)
CHANGED_PROPOSAL = json.dumps({**CONFIG, "weights": {
    **CONFIG["weights"], "architecture": 17, "maintainability": 18}})

COMMENTED = """# Config version.
version = 1
[weights]  # weights block
architecture = 18
security = 14
note = "a # inside a string is not a comment"
"""


def test_comments_are_read_and_string_contents_are_kept():
    value, err = parsing.parse_document(COMMENTED)
    assert err is None
    assert value["version"] == 1
    assert value["weights"]["architecture"] == 18
    assert value["weights"]["note"] == "a # inside a string is not a comment"


def test_strip_keeps_line_count_so_error_positions_still_match():
    assert parsing.strip_comments(COMMENTED).count("\n") == COMMENTED.count("\n")


def test_duplicate_keys_are_refused():
    value, err = parsing.parse_document("version = 1\nversion = 1\n")
    assert value is None
    assert err == 'sets the key "version" more than once'


def test_proposal_json_still_refuses_a_key_set_twice():
    value, err = parsing.parse_proposal('{"version": 1, "version": 1}')
    assert value is None
    assert 'sets the key "version" more than once' in err


def test_plain_toml_has_no_comments_and_commented_toml_does():
    assert parsing.has_comments('version = 1\n') is False
    assert parsing.has_comments(COMMENTED) is True


def test_dry_run_refuses_to_replace_a_commented_file():
    outcome = write_gate.check_proposal(CHANGED_PROPOSAL, FULL.encode())
    assert outcome.status == write_gate.GateStatus.EXISTING_HAS_COMMENTS
    assert not outcome.succeeded
    assert any("delete them" in line for line in outcome.review)


def test_dry_run_reports_unchanged_for_a_commented_file_with_the_same_values():
    outcome = write_gate.check_proposal(UNCHANGED_PROPOSAL, FULL.encode())
    assert outcome.status == write_gate.GateStatus.UNCHANGED


class _Port:
    """Records calls; must never be reached when the gate refuses."""

    def __init__(self, prior: bytes):
        self.prior = prior
        self.writes = 0

    def create(self, data):
        self.writes += 1
        return "created", None

    def replace(self, data):
        self.writes += 1
        return "replaced", None

    def read(self):
        return self.prior

    def restore(self, prior):
        pass

    def obstruction(self):
        return None


def test_save_refuses_to_overwrite_a_commented_file_even_with_force():
    fingerprint = write_gate._prepare_proposal(CHANGED_PROPOSAL).fingerprint
    port = _Port(FULL.encode())
    outcome = write_gate.save_reviewed_proposal(CHANGED_PROPOSAL, fingerprint, port, force=True)
    assert outcome.status == write_gate.GateStatus.REFUSED_COMMENTS
    assert port.writes == 0
