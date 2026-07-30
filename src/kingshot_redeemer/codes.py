import csv
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

CODE_PATTERN = re.compile(r"^[A-Za-z0-9]{4,20}$")


@dataclass(frozen=True)
class GiftCode:
    value: str
    discovered_at: datetime | None = None
    expires_at: datetime | None = None
    source_url: str | None = None
    enabled: bool = True


@dataclass(frozen=True)
class CodeCheck:
    code: GiftCode
    format_ok: bool
    note: str


def _parse_datetime(value: str) -> datetime | None:
    normalized = value.strip()
    if not normalized:
        return None
    parsed = datetime.fromisoformat(normalized.replace("Z", "+00:00"))
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


def _parse_enabled(value: str) -> bool:
    normalized = value.strip().lower()
    if not normalized:
        return True
    if normalized in {"true", "1", "yes"}:
        return True
    if normalized in {"false", "0", "no"}:
        return False
    raise ValueError(f"Nilai enabled tidak valid: {value}")


def load_code_checks(path: Path) -> list[CodeCheck]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or "gift_code" not in reader.fieldnames:
            raise ValueError("CSV gift code harus memiliki kolom gift_code.")

        checks = []
        seen = set()
        for row in reader:
            value = row.get("gift_code", "").strip()
            code = GiftCode(
                value=value,
                discovered_at=_parse_datetime(row.get("discovered_at", "")),
                expires_at=_parse_datetime(row.get("expires_at", "")),
                source_url=row.get("source_url", "").strip() or None,
                enabled=_parse_enabled(row.get("enabled", "")),
            )
            if not value:
                note = "kosong"
            elif value in seen:
                note = "duplikat"
            elif not CODE_PATTERN.fullmatch(value):
                note = "format tidak valid (A-Z/a-z/0-9, panjang 4-20)"
            else:
                note = "valid"
            seen.add(value)
            checks.append(CodeCheck(code=code, format_ok=note == "valid", note=note))
    return checks


def select_codes(checks: list[CodeCheck], now: datetime | None = None) -> list[GiftCode]:
    current = now or datetime.now(UTC)
    return [
        check.code
        for check in checks
        if check.format_ok
        and check.code.enabled
        and (check.code.expires_at is None or check.code.expires_at > current)
    ]
