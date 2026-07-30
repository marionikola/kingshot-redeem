# Kingshot Redeemer

Safe browser-assisted gift-code helper for the official Kingshot Gift Code Center.

## Safety boundaries

- Uses the official browser form only.
- Requires Player ID and Kingdom.
- Preserves case-sensitive gift codes.
- Defaults to dry-run and never clicks Confirm unless `--execute` is supplied and confirmed.
- Stops on unknown, validation, rate-limit, or browser failures.
- Does not call private APIs, reproduce signatures, rotate proxies, or bypass anti-bot controls.

## Setup

```bash
uv sync --group dev
uv run playwright install chromium
cp config/accounts.example.csv config/accounts.local.csv
```

Edit `config/accounts.local.csv` locally. It is ignored by Git.

## Validate codes

```bash
uv run kingshot validate-codes
```

The first 10 rows in `data/gift_codes.csv` are the latest researched candidates as of 2026-07-30. Uncorroborated or expired entries remain disabled for audit history. `Kingshot888` and `VIP777` are the corroborated non-expired defaults.

## Dry-run one code

```bash
uv run kingshot redeem --dry-run --limit 1
```

Dry-run fills the official form but does not click the main Confirm button.

## Execute one code

```bash
uv run kingshot redeem --execute --limit 1
```

Execution requires typing `EXECUTE` in the terminal. Execute mode always uses a headed browser. Use it only after verifying the displayed account and exact selected code.

## Manual assist

```bash
uv run kingshot manual-assist
```

## Documentation

- `docs/redeem_how_to.md` documents dry-run and execution safeguards.
- `docs/manual_assist_how_to.md` documents the clipboard-assisted workflow.
- `docs/superpowers/specs/2026-07-30-kingshot-redeemer-clean-architecture-design.md` records architecture and development direction.

## Legacy

Unsupported historical scripts and reports are retained under `legacy/`.
