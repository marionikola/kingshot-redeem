from datetime import UTC, datetime

from playwright.sync_api import (
    Page,
    TimeoutError as PlaywrightTimeoutError,
    sync_playwright,
)

from kingshot_redeemer.accounts import Account
from kingshot_redeemer.codes import GiftCode
from kingshot_redeemer.results import RedemptionResult, RedemptionStatus

GIFT_URL = "https://ks-giftcode.centurygame.com/"
STOP_STATUSES = {
    RedemptionStatus.RATE_LIMITED,
    RedemptionStatus.VALIDATION_ERROR,
    RedemptionStatus.UNKNOWN,
    RedemptionStatus.FAILED,
}


class PageContractError(RuntimeError):
    pass


def map_browser_message(message: str) -> RedemptionStatus:
    normalized = " ".join(message.lower().split())
    if "already" in normalized and ("redeem" in normalized or "used" in normalized):
        return RedemptionStatus.ALREADY_REDEEMED
    if "expired" in normalized or "expire" in normalized:
        return RedemptionStatus.EXPIRED
    if "invalid" in normalized:
        return RedemptionStatus.INVALID
    if "too many" in normalized or "frequent" in normalized or "rate limit" in normalized:
        return RedemptionStatus.RATE_LIMITED
    if "please enter" in normalized or "required" in normalized:
        return RedemptionStatus.VALIDATION_ERROR
    if "success" in normalized or "rewards will be" in normalized:
        return RedemptionStatus.SUCCESS
    return RedemptionStatus.UNKNOWN


def validate_page_contract(page: Page) -> None:
    fields = [
        (page.get_by_placeholder("Player ID"), 10, "Player ID"),
        (page.get_by_placeholder("Kingdom"), 10, "Kingdom"),
        (page.get_by_placeholder("Enter Gift Code"), 20, "Gift Code"),
    ]
    for locator, expected_max_length, label in fields:
        if locator.count() != 1:
            raise PageContractError(f"Field {label} tidak ditemukan secara unik.")
        actual = locator.evaluate("element => element.maxLength")
        if actual != expected_max_length:
            raise PageContractError(
                f"Batas {label} berubah: expected={expected_max_length}, actual={actual}."
            )
    if page.locator(".exchange_btn").count() != 1:
        raise PageContractError("Tombol redeem utama tidak ditemukan secara unik.")


def redeem_one(
    page: Page, account: Account, code: GiftCode, dry_run: bool
) -> RedemptionResult:
    page.get_by_placeholder("Player ID").fill(account.player_id)
    page.get_by_placeholder("Kingdom").fill(account.kingdom or "")
    page.get_by_placeholder("Enter Gift Code").fill(code.value)

    if dry_run:
        return RedemptionResult(
            account_name=account.name,
            player_id=account.player_id,
            gift_code=code.value,
            status=RedemptionStatus.DRY_RUN_READY,
            message="Fields validated; main Confirm was not clicked.",
            recorded_at=datetime.now(UTC),
        )

    page.locator(".exchange_btn").click()
    modal = page.locator(".message_modal")
    try:
        modal.wait_for(state="visible", timeout=15_000)
        message = modal.locator(".msg").inner_text().strip()
        status = map_browser_message(message)
        modal.locator(".confirm_btn").click()
        modal.wait_for(state="hidden", timeout=5_000)
    except PlaywrightTimeoutError as exc:
        return RedemptionResult(
            account_name=account.name,
            player_id=account.player_id,
            gift_code=code.value,
            status=RedemptionStatus.FAILED,
            message=f"Browser timeout: {exc}",
            recorded_at=datetime.now(UTC),
        )

    return RedemptionResult(
        account_name=account.name,
        player_id=account.player_id,
        gift_code=code.value,
        status=status,
        message=message,
        recorded_at=datetime.now(UTC),
    )


def run_browser(
    account: Account,
    codes: list[GiftCode],
    *,
    dry_run: bool = True,
    headless: bool = False,
    url: str = GIFT_URL,
) -> list[RedemptionResult]:
    results = []
    browser = None
    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch(headless=headless)
            page = browser.new_page()
            page.goto(url, wait_until="domcontentloaded", timeout=30_000)
            validate_page_contract(page)
            for code in codes:
                result = redeem_one(page, account, code, dry_run=dry_run)
                results.append(result)
                if result.status in STOP_STATUSES:
                    break
        except Exception as exc:
            failed_code = codes[len(results)].value if len(results) < len(codes) else ""
            results.append(
                RedemptionResult(
                    account_name=account.name,
                    player_id=account.player_id,
                    gift_code=failed_code,
                    status=RedemptionStatus.FAILED,
                    message=f"Browser failure: {exc}",
                    recorded_at=datetime.now(UTC),
                )
            )
        finally:
            if browser is not None:
                browser.close()
    return results
