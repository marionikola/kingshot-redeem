from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

from kingshot_redeemer.accounts import Account
from kingshot_redeemer.browser import redeem_one, run_browser, validate_page_contract
from kingshot_redeemer.codes import GiftCode
from kingshot_redeemer.results import RedemptionStatus


@pytest.fixture
def page():
    fixture = Path(__file__).parent / "fixtures" / "redeem.html"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(fixture.resolve().as_uri())
        yield page
        browser.close()


def test_page_fixture_matches_live_contract(page):
    validate_page_contract(page)


def test_dry_run_fills_exact_case_without_clicking(page):
    account = Account(name="primary", player_id="123456789", kingdom="1234")

    result = redeem_one(page, account, GiftCode("847QgrmKx"), dry_run=True)

    assert result.status is RedemptionStatus.DRY_RUN_READY
    assert page.get_by_placeholder("Enter Gift Code").input_value() == "847QgrmKx"
    assert page.evaluate("window.submitCount") == 0


def test_success_reads_and_dismisses_modal(page):
    account = Account(name="primary", player_id="123456789", kingdom="1234")

    result = redeem_one(page, account, GiftCode("Success123"), dry_run=False)

    assert result.status is RedemptionStatus.SUCCESS
    assert page.locator(".message_modal").is_hidden()


def test_modal_is_dismissed_before_processing_next_code(page):
    account = Account(name="primary", player_id="123456789", kingdom="1234")

    first = redeem_one(page, account, GiftCode("Success123"), dry_run=False)
    second = redeem_one(page, account, GiftCode("Used123"), dry_run=False)

    assert [first.status, second.status] == [
        RedemptionStatus.SUCCESS,
        RedemptionStatus.ALREADY_REDEEMED,
    ]
    assert page.evaluate("window.submitCount") == 2


def test_missing_kingdom_records_validation_error(page):
    account = Account(name="primary", player_id="123456789")

    result = redeem_one(page, account, GiftCode("Success123"), dry_run=False)

    assert result.status is RedemptionStatus.VALIDATION_ERROR
    assert result.message == "Please enter your kingdom code"
    assert page.locator(".message_modal").is_hidden()


def test_unknown_message_stays_unknown_and_modal_is_dismissed(page):
    account = Account(name="primary", player_id="123456789", kingdom="1234")

    result = redeem_one(page, account, GiftCode("Mystery123"), dry_run=False)

    assert result.status is RedemptionStatus.UNKNOWN
    assert page.locator(".message_modal").is_hidden()


def test_run_browser_stops_after_unknown_message():
    fixture = Path(__file__).parent / "fixtures" / "redeem.html"
    account = Account(name="primary", player_id="123456789", kingdom="1234")

    results = run_browser(
        account,
        [GiftCode("Mystery123"), GiftCode("Success123")],
        dry_run=False,
        headless=True,
        url=fixture.resolve().as_uri(),
    )

    assert [result.status for result in results] == [RedemptionStatus.UNKNOWN]


def test_run_browser_records_failed_when_page_contract_changes(tmp_path: Path):
    broken = tmp_path / "broken.html"
    broken.write_text("<html><body>changed page</body></html>", encoding="utf-8")
    account = Account(name="primary", player_id="123456789", kingdom="1234")

    results = run_browser(
        account,
        [GiftCode("Success123")],
        dry_run=True,
        headless=True,
        url=broken.resolve().as_uri(),
    )

    assert [result.status for result in results] == [RedemptionStatus.FAILED]
