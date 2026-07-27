"""Tests for the isolated byte-exact report hash."""

import pytest

from eletrocopilot.engineering.provenance import report_file_hash


def test_equal_bytes_have_equal_report_file_hash() -> None:
    content = b"# Relatorio\n"

    assert report_file_hash(content) == report_file_hash(content)
    assert len(report_file_hash(content)) == 64
    assert report_file_hash(content) == report_file_hash(bytes(content))


def test_one_changed_byte_changes_report_file_hash() -> None:
    assert report_file_hash(b"report-a") != report_file_hash(b"report-b")


def test_report_file_hash_accepts_only_bytes() -> None:
    with pytest.raises(TypeError, match="bytes"):
        report_file_hash("report")  # type: ignore[arg-type]
