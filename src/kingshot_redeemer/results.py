import json
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from tempfile import NamedTemporaryFile

from kingshot_redeemer.accounts import mask_player_id


class RedemptionStatus(StrEnum):
    DRY_RUN_READY = "DRY_RUN_READY"
    SUCCESS = "SUCCESS"
    ALREADY_REDEEMED = "ALREADY_REDEEMED"
    EXPIRED = "EXPIRED"
    INVALID = "INVALID"
    RATE_LIMITED = "RATE_LIMITED"
    VALIDATION_ERROR = "VALIDATION_ERROR"
    UNKNOWN = "UNKNOWN"
    FAILED = "FAILED"


@dataclass(frozen=True)
class RedemptionResult:
    account_name: str
    player_id: str
    gift_code: str
    status: RedemptionStatus
    message: str
    recorded_at: datetime


def _serialize(result: RedemptionResult) -> dict[str, str]:
    return {
        "account_name": result.account_name,
        "player_id": mask_player_id(result.player_id),
        "gift_code": result.gift_code,
        "status": result.status.value,
        "message": result.message,
        "recorded_at": result.recorded_at.isoformat(),
    }


def save_report(
    results: list[RedemptionResult], output_dir: Path, now: datetime | None = None
) -> Path:
    generated_at = now or datetime.now(UTC)
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / f"redeem-{generated_at:%Y%m%d-%H%M%S}.json"
    payload = {
        "generated_at": generated_at.isoformat(),
        "results": [_serialize(result) for result in results],
    }
    with NamedTemporaryFile(
        "w",
        encoding="utf-8",
        dir=output_dir,
        prefix=target.name,
        suffix=".tmp",
        delete=False,
    ) as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        temporary = Path(handle.name)
    temporary.replace(target)
    return target
