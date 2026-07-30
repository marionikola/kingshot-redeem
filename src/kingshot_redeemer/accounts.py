import csv
import re
from dataclasses import dataclass, replace
from pathlib import Path

IDENTIFIER_PATTERN = re.compile(r"^\d{1,10}$")


@dataclass(frozen=True)
class Account:
    name: str
    player_id: str
    kingdom: str | None = None


def _validate_identifier(value: str, label: str) -> str:
    normalized = value.strip()
    if not IDENTIFIER_PATTERN.fullmatch(normalized):
        raise ValueError(f"{label} harus 1-10 digit.")
    return normalized


def load_accounts(path: Path) -> list[Account]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"name", "player_id", "kingdom"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV akun harus memiliki kolom name, player_id, dan kingdom.")

        accounts = []
        for row in reader:
            player_id = _validate_identifier(row.get("player_id", ""), "Player ID")
            raw_kingdom = row.get("kingdom", "").strip()
            kingdom = _validate_identifier(raw_kingdom, "Kingdom") if raw_kingdom else None
            accounts.append(
                Account(
                    name=row.get("name", "").strip() or player_id,
                    player_id=player_id,
                    kingdom=kingdom,
                )
            )
    if not accounts:
        raise ValueError("CSV akun tidak berisi akun.")
    return accounts


def with_kingdom(account: Account, kingdom: str) -> Account:
    return replace(account, kingdom=_validate_identifier(kingdom, "Kingdom"))


def mask_player_id(player_id: str) -> str:
    visible = player_id[-4:]
    return "*" * max(0, len(player_id) - len(visible)) + visible
