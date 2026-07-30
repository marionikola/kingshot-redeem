import pytest

from kingshot_redeemer.accounts import Account
from kingshot_redeemer.cli import (
    build_parser,
    main,
    manual_steps,
    resolve_kingdom,
    validate_browser_mode,
)
from kingshot_redeemer.codes import GiftCode


def test_redeem_defaults_to_dry_run():
    args = build_parser().parse_args(["redeem"])

    assert args.execute is False


@pytest.mark.parametrize("value", ["0", "-1"])
def test_redeem_rejects_non_positive_limit(value: str):
    with pytest.raises(SystemExit):
        build_parser().parse_args(["redeem", "--limit", value])


def test_manual_steps_include_player_id_kingdom_then_exact_codes():
    account = Account(name="primary", player_id="123456789", kingdom="1234")

    assert manual_steps(account, [GiftCode("847QgrmKx")]) == [
        ("PLAYER_ID", "123456789"),
        ("KINGDOM", "1234"),
        ("GIFT_CODE", "847QgrmKx"),
    ]


def test_resolve_kingdom_prefers_cli_override():
    account = Account(name="primary", player_id="123456789")

    resolved = resolve_kingdom(account, "4321", lambda _: "9999")

    assert resolved.kingdom == "4321"


def test_resolve_kingdom_prompts_when_missing():
    account = Account(name="primary", player_id="123456789")

    resolved = resolve_kingdom(account, None, lambda _: "1234")

    assert resolved.kingdom == "1234"


def test_execute_mode_rejects_headless_browser():
    with pytest.raises(ValueError, match="headed"):
        validate_browser_mode(execute=True, headless=True)


def test_main_aborts_before_browser_when_kingdom_is_empty(
    tmp_path, monkeypatch, capsys
):
    account_file = tmp_path / "accounts.csv"
    account_file.write_text(
        "name,player_id,kingdom\nprimary,123456789,\n", encoding="utf-8"
    )
    code_file = tmp_path / "codes.csv"
    code_file.write_text("gift_code\nKingshot888\n", encoding="utf-8")
    output_dir = tmp_path / "output"
    monkeypatch.setattr("builtins.input", lambda _: "")

    def fail_if_browser_starts(*args, **kwargs):
        raise AssertionError("browser must not start without Kingdom")

    monkeypatch.setattr("kingshot_redeemer.cli.run_browser", fail_if_browser_starts)

    exit_code = main(
        [
            "redeem",
            "--account-file",
            str(account_file),
            "--code-file",
            str(code_file),
            "--output-dir",
            str(output_dir),
            "--headless",
        ]
    )

    assert exit_code == 2
    assert "Kingdom kosong" in capsys.readouterr().err
    assert not output_dir.exists()


def test_main_aborts_before_browser_when_no_active_codes(
    tmp_path, monkeypatch, capsys
):
    account_file = tmp_path / "accounts.csv"
    account_file.write_text(
        "name,player_id,kingdom\nprimary,123456789,1234\n", encoding="utf-8"
    )
    code_file = tmp_path / "codes.csv"
    code_file.write_text(
        "gift_code,enabled\nDisabled123,false\n", encoding="utf-8"
    )

    def fail_if_browser_starts(*args, **kwargs):
        raise AssertionError("browser must not start without active codes")

    monkeypatch.setattr("kingshot_redeemer.cli.run_browser", fail_if_browser_starts)

    exit_code = main(
        [
            "redeem",
            "--account-file",
            str(account_file),
            "--code-file",
            str(code_file),
            "--output-dir",
            str(tmp_path / "output"),
            "--headless",
        ]
    )

    assert exit_code == 2
    assert "Tidak ada gift code aktif" in capsys.readouterr().err
