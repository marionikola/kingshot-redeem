from pathlib import Path

import pytest

from kingshot_redeemer.accounts import Account, load_accounts, mask_player_id, with_kingdom


def test_load_accounts_accepts_missing_kingdom(tmp_path: Path):
    path = tmp_path / "accounts.csv"
    path.write_text("name,player_id,kingdom\nprimary,123456789,\n", encoding="utf-8")

    assert load_accounts(path) == [
        Account(name="primary", player_id="123456789", kingdom=None)
    ]


@pytest.mark.parametrize("player_id", ["", "12345678901", "12A34"])
def test_load_accounts_rejects_invalid_player_id(tmp_path: Path, player_id: str):
    path = tmp_path / "accounts.csv"
    path.write_text(f"name,player_id,kingdom\nprimary,{player_id},1\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Player ID"):
        load_accounts(path)


def test_with_kingdom_validates_and_returns_new_account():
    account = Account(name="primary", player_id="123456789")

    assert with_kingdom(account, "1234") == Account(
        name="primary", player_id="123456789", kingdom="1234"
    )


@pytest.mark.parametrize("kingdom", ["12345678901", "12A34"])
def test_load_accounts_rejects_invalid_kingdom(tmp_path: Path, kingdom: str):
    path = tmp_path / "accounts.csv"
    path.write_text(
        f"name,player_id,kingdom\nprimary,123456789,{kingdom}\n", encoding="utf-8"
    )

    with pytest.raises(ValueError, match="Kingdom"):
        load_accounts(path)


def test_mask_player_id_leaves_only_last_four_digits_visible():
    assert mask_player_id("123456789") == "*****0087"
