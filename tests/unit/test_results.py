import json
from datetime import UTC, datetime
from pathlib import Path

from kingshot_redeemer.results import RedemptionResult, RedemptionStatus, save_report


def test_report_masks_player_id_and_preserves_code_case(tmp_path: Path):
    result = RedemptionResult(
        account_name="primary",
        player_id="123456789",
        gift_code="847QgrmKx",
        status=RedemptionStatus.SUCCESS,
        message="Success",
        recorded_at=datetime(2026, 7, 30, 12, 0, tzinfo=UTC),
    )

    report_path = save_report(
        [result], tmp_path, now=datetime(2026, 7, 30, 12, 1, tzinfo=UTC)
    )
    payload = json.loads(report_path.read_text(encoding="utf-8"))

    assert report_path.name == "redeem-20260730-120100.json"
    assert payload["results"][0]["player_id"] == "*****0087"
    assert payload["results"][0]["gift_code"] == "847QgrmKx"
    assert payload["results"][0]["status"] == "SUCCESS"


def test_save_report_replaces_existing_target_atomically(tmp_path: Path):
    now = datetime(2026, 7, 30, 12, 1, tzinfo=UTC)
    target = tmp_path / "redeem-20260730-120100.json"
    target.write_text("stale", encoding="utf-8")

    save_report([], tmp_path, now=now)

    assert json.loads(target.read_text(encoding="utf-8"))["results"] == []
    assert list(tmp_path.glob("*.tmp")) == []
