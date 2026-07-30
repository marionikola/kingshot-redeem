import argparse
import subprocess
import sys
from pathlib import Path
from typing import Callable

from kingshot_redeemer.accounts import Account, load_accounts, mask_player_id, with_kingdom
from kingshot_redeemer.browser import run_browser
from kingshot_redeemer.codes import GiftCode, load_code_checks, select_codes
from kingshot_redeemer.results import save_report

DEFAULT_ACCOUNT_PATH = Path("config/accounts.local.csv")
DEFAULT_CODE_PATH = Path("data/gift_codes.csv")
DEFAULT_OUTPUT_PATH = Path("output")


def _positive_int(value: str) -> int:
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be greater than zero")
    return parsed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="kingshot")
    subcommands = parser.add_subparsers(dest="command", required=True)

    validate = subcommands.add_parser("validate-codes")
    validate.add_argument("--code-file", type=Path, default=DEFAULT_CODE_PATH)

    manual = subcommands.add_parser("manual-assist")
    manual.add_argument("--account-file", type=Path, default=DEFAULT_ACCOUNT_PATH)
    manual.add_argument("--code-file", type=Path, default=DEFAULT_CODE_PATH)
    manual.add_argument("--kingdom")

    redeem = subcommands.add_parser("redeem")
    redeem.add_argument("--account-file", type=Path, default=DEFAULT_ACCOUNT_PATH)
    redeem.add_argument("--code-file", type=Path, default=DEFAULT_CODE_PATH)
    redeem.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_PATH)
    redeem.add_argument("--kingdom")
    redeem.add_argument("--limit", type=_positive_int, default=None)
    redeem.add_argument("--headless", action="store_true")
    mode = redeem.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", dest="execute", action="store_false")
    mode.add_argument("--execute", dest="execute", action="store_true")
    redeem.set_defaults(execute=False)
    return parser


def manual_steps(account: Account, codes: list[GiftCode]) -> list[tuple[str, str]]:
    if not account.kingdom:
        raise ValueError("Kingdom wajib tersedia untuk manual assist.")
    return [
        ("PLAYER_ID", account.player_id),
        ("KINGDOM", account.kingdom),
        *[("GIFT_CODE", code.value) for code in codes],
    ]


def resolve_kingdom(
    account: Account,
    override: str | None,
    input_fn: Callable[[str], str] | None = None,
) -> Account:
    if override:
        return with_kingdom(account, override)
    if account.kingdom:
        return account
    supplied = (input_fn or input)("Kingdom: ").strip()
    if not supplied:
        raise ValueError("Kingdom kosong; proses dihentikan sebelum submit.")
    return with_kingdom(account, supplied)


def validate_browser_mode(*, execute: bool, headless: bool) -> None:
    if execute and headless:
        raise ValueError("Execute mode wajib menggunakan browser headed.")


def _copy(value: str) -> None:
    subprocess.run(["pbcopy"], input=value, text=True, check=True)


def _run(args: argparse.Namespace) -> int:
    checks = load_code_checks(args.code_file)
    if args.command == "validate-codes":
        for check in checks:
            print(f"{check.code.value or '<empty>'}: {check.note}")
        return 0 if all(check.format_ok for check in checks) else 1

    if args.command == "redeem":
        validate_browser_mode(execute=args.execute, headless=args.headless)

    accounts = load_accounts(args.account_file)
    account = resolve_kingdom(accounts[0], args.kingdom)
    codes = select_codes(checks)
    if not codes:
        raise ValueError("Tidak ada gift code aktif yang dapat diproses.")

    if args.command == "manual-assist":
        for label, value in manual_steps(account, codes):
            answer = input(f"Copy {label}? [Enter/q] ")
            if answer.strip().lower() == "q":
                break
            _copy(value)
        return 0

    selected = codes[: args.limit] if args.limit is not None else codes
    if args.execute:
        print(f"Account: {account.name} ({mask_player_id(account.player_id)})")
        print(f"Codes ({len(selected)}): {', '.join(code.value for code in selected)}")
        if input("Type EXECUTE to continue: ").strip() != "EXECUTE":
            print("Execution cancelled before browser submission.")
            return 2
    results = run_browser(
        account,
        selected,
        dry_run=not args.execute,
        headless=args.headless,
    )
    report = save_report(results, args.output_dir)
    print(f"Report: {report}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return _run(args)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
