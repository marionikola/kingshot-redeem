# Kingshot Redeem How-To

Panduan ini menjelaskan alur browser yang didukung untuk satu akun dan pemrosesan kode secara berurutan.

## Konfigurasi akun

Salin contoh konfigurasi:

```bash
cp config/accounts.example.csv config/accounts.local.csv
```

Kolom CSV:

- `name`: label lokal akun.
- `player_id`: 1-10 digit.
- `kingdom`: opsional di file, tetapi wajib sebelum browser dijalankan.

Gunakan `--kingdom 1234` untuk override lokal. Jika Kingdom tidak ada, CLI meminta input. Jawaban kosong menghasilkan exit code `2` sebelum browser dibuka.

## Konfigurasi gift code

`data/gift_codes.csv` mendukung `gift_code`, `discovered_at`, `expires_at`, `source_url`, dan `enabled`.

- Casing dipertahankan persis dari CSV sampai field browser dan report.
- Format valid adalah 4-20 karakter ASCII alfanumerik.
- Kode disabled, expired, duplicate, atau invalid tidak dipilih.
- Sumber pihak ketiga adalah metadata riset; modal resmi tetap menjadi otoritas hasil.

## Dry-run

```bash
uv run kingshot redeem --dry-run --limit 1
```

Dry-run adalah default. CLI membuka halaman resmi, memvalidasi kontrak field, lalu mengisi Player ID, Kingdom, dan satu gift code. Tombol `.exchange_btn` tidak diklik. Report mencatat `DRY_RUN_READY` dengan Player ID yang dimasking.

## Execute

```bash
uv run kingshot redeem --execute --limit 1
```

Gunakan `--limit 1` pada eksekusi pertama. CLI menampilkan label akun, Player ID yang dimasking, dan exact selected code. Eksekusi hanya berjalan setelah operator mengetik `EXECUTE`. Mode execute menolak `--headless` agar operator dapat memverifikasi browser.

Nilai `--limit` harus lebih besar dari nol. Jika tidak ada kode aktif setelah filtering, CLI berhenti sebelum browser dibuka.

Setiap kode diproses berurutan:

```text
fill fields -> click Confirm -> wait visible modal -> read message -> map status -> dismiss modal
```

## Report dan stop status

Report JSON disimpan di `output/redeem-YYYYMMDD-HHMMSS.json`. Player ID dimasking, gift code mempertahankan casing, dan pesan modal asli disimpan.

Proses berhenti setelah:

- `RATE_LIMITED`
- `VALIDATION_ERROR`
- `UNKNOWN`
- `FAILED`

`SUCCESS`, `ALREADY_REDEEMED`, `EXPIRED`, dan `INVALID` adalah hasil resmi per kode dan dapat dilanjutkan secara berurutan bila lebih dari satu kode dipilih.

## Batas keamanan

- Default URL hanya `https://ks-giftcode.centurygame.com/`.
- Tidak ada direct API, signature/salt reproduction, proxy rotation, TLS impersonation, CAPTCHA bypass, atau anti-bot evasion.
- Browser Chromium diinstal secara eksplisit melalui `uv run playwright install chromium`; CLI normal tidak mengunduh browser secara diam-diam.
- Akun lokal, report, cache, browser state, screenshot, dan artifact Playwright tidak boleh di-commit.
