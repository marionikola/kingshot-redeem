import pytest

from kingshot_redeemer.browser import map_browser_message
from kingshot_redeemer.results import RedemptionStatus


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        (
            "Redemption successful. Rewards will be sent to your mail.",
            RedemptionStatus.SUCCESS,
        ),
        (
            "This gift code has already been redeemed.",
            RedemptionStatus.ALREADY_REDEEMED,
        ),
        ("The gift code has expired.", RedemptionStatus.EXPIRED),
        ("Invalid gift code.", RedemptionStatus.INVALID),
        ("Too many requests, please try again later.", RedemptionStatus.RATE_LIMITED),
        ("Please enter your kingdom code", RedemptionStatus.VALIDATION_ERROR),
        ("Unexpected campaign response", RedemptionStatus.UNKNOWN),
    ],
)
def test_map_browser_message(message: str, expected: RedemptionStatus):
    assert map_browser_message(message) is expected
