"""JSONC support: comments are read, and the write gate never rewrites a file that has them.

Driving ports: parsing.parse_document, parsing.has_comments, write_gate.check_proposal,
write_gate.save_reviewed_proposal.
"""

from __future__ import annotations

from pathlib import Path

from ._loader import write_gate
from fitness_config import parsing

REPO = Path(__file__).resolve().parents[3]
FULL = (REPO / "fitness-config.jsonc").read_text(encoding="utf-8")
# Same weights total (100), one value moved: a valid, different proposal.
CHANGED = FULL.replace('"architecture": 18', '"architecture": 17').replace(
    '"maintainability": 17', '"maintainability": 18')

COMMENTED = """{
  // Config version.
  "version": 1,
  /* weights block */
  "weights": {"architecture": 18, "security": 14}, // trailing note
  "note": "a // inside a string is not a comment"
}
"""


def test_comments_are_read_and_string_contents_are_kept():
    value, err = parsing.parse_document(COMMENTED)
    assert err is None
    assert value["version"] == 1
    assert value["weights"]["architecture"] == 18
    assert value["note"] == "a // inside a string is not a comment"


def test_strip_keeps_line_count_so_error_positions_still_match():
    assert parsing.strip_comments(COMMENTED).count("\n") == COMMENTED.count("\n")


def test_duplicate_keys_are_still_refused_when_comments_are_present():
    value, err = parsing.parse_document('{"version": 1, // dup\n"version": 1}')
    assert value is None
    assert 'sets the key "version" more than once' in err


def test_plain_json_has_no_comments():
    assert parsing.has_comments('{"version": 1}') is False
    assert parsing.has_comments(COMMENTED) is True


def test_dry_run_refuses_to_replace_a_commented_file():
    outcome = write_gate.check_proposal(CHANGED, FULL.encode())
    assert outcome.status == write_gate.GateStatus.EXISTING_HAS_COMMENTS
    assert not outcome.succeeded
    assert any("delete them" in line for line in outcome.review)


def test_dry_run_reports_unchanged_for_a_commented_file_with_the_same_values():
    same = parsing.strip_comments(FULL)
    outcome = write_gate.check_proposal(same, FULL.encode())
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
    fingerprint = write_gate._prepare_proposal(CHANGED).fingerprint
    port = _Port(FULL.encode())
    outcome = write_gate.save_reviewed_proposal(CHANGED, fingerprint, port, force=True)
    assert outcome.status == write_gate.GateStatus.REFUSED_COMMENTS
    assert port.writes == 0
