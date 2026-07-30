from datetime import UTC, datetime
from pathlib import Path

from kingshot_redeemer.codes import GiftCode, load_code_checks, select_codes


def test_loader_preserves_mixed_case_and_legacy_csv(tmp_path: Path):
    path = tmp_path / "codes.csv"
    path.write_text("gift_code\n847QgrmKx\nKingshot888\n", encoding="utf-8")

    checks = load_code_checks(path)

    assert [check.code.value for check in checks] == ["847QgrmKx", "Kingshot888"]
    assert all(check.format_ok for check in checks)


def test_loader_marks_exact_duplicates_without_merging_different_case(tmp_path: Path):
    path = tmp_path / "codes.csv"
    path.write_text("gift_code\nCode123\nCode123\nCODE123\n", encoding="utf-8")

    checks = load_code_checks(path)

    assert [check.note for check in checks] == ["valid", "duplikat", "valid"]


def test_extended_csv_filters_disabled_expired_and_invalid_codes(tmp_path: Path):
    path = tmp_path / "codes.csv"
    path.write_text(
        "gift_code,discovered_at,expires_at,source_url,enabled\n"
        "Active123,2026-07-30T00:00:00Z,,https://example.com,true\n"
        "Expired123,2026-07-01T00:00:00Z,2026-07-02T00:00:00Z,https://example.com,true\n"
        "Disabled123,2026-07-30T00:00:00Z,,https://example.com,false\n"
        "BAD-CODE,,,,true\n",
        encoding="utf-8",
    )

    selected = select_codes(load_code_checks(path), now=datetime(2026, 7, 30, tzinfo=UTC))

    assert selected == [
        GiftCode(
            value="Active123",
            discovered_at=datetime(2026, 7, 30, tzinfo=UTC),
            source_url="https://example.com",
        )
    ]


def test_twenty_characters_are_valid_and_twenty_one_are_rejected(tmp_path: Path):
    path = tmp_path / "codes.csv"
    path.write_text(f"gift_code\n{'A' * 20}\n{'B' * 21}\n", encoding="utf-8")

    checks = load_code_checks(path)

    assert checks[0].format_ok is True
    assert checks[1].format_ok is False


def test_loader_rejects_too_short_and_internal_whitespace(tmp_path: Path):
    path = tmp_path / "codes.csv"
    path.write_text("gift_code\nABC\nAB CD\n", encoding="utf-8")

    checks = load_code_checks(path)

    assert [check.format_ok for check in checks] == [False, False]
