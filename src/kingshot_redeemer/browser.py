from kingshot_redeemer.results import RedemptionStatus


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
