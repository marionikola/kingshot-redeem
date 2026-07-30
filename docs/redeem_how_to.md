# Panduan Redeem Aman

Panduan ini menjelaskan penggunaan mode browser untuk satu akun dan gift code
yang diproses secara berurutan. Baca `docs/USAGE.md` terlebih dahulu untuk
instalasi dan referensi seluruh opsi CLI.

## 1. Siapkan Akun Lokal

```bash
cp config/accounts.example.csv config/accounts.local.csv
```

Format CSV:

```csv
name,player_id,kingdom
primary,123456789,1234
```

- `name`: label lokal akun.
- `player_id`: 1-10 digit.
- `kingdom`: 1-10 digit; boleh kosong di file dan diberikan melalui
  `--kingdom` atau prompt terminal.

Nilai contoh bersifat fiktif. Jangan menambahkan file akun lokal ke Git.

## 2. Validasi Gift Code

```bash
uv run kingshot validate-codes
```

File default `data/gift_codes.csv` mendukung kolom `gift_code`,
`discovered_at`, `expires_at`, `source_url`, dan `enabled`.

- Casing kode dipertahankan persis.
- Format yang diterima adalah 4-20 karakter ASCII alfanumerik.
- Kode invalid, duplicate, disabled, atau expired tidak diproses.
- Metadata sumber bukan bukti keberhasilan; modal resmi adalah otoritas hasil.

## 3. Jalankan Dry-Run

```bash
uv run kingshot redeem --dry-run --limit 1
```

`dry-run` adalah default. Browser membuka halaman resmi, memeriksa kontrak
field, lalu mengisi Player ID, Kingdom, dan satu gift code. Tombol Confirm
utama tidak diklik.

Dry-run dapat dijalankan headless:

```bash
uv run kingshot redeem --dry-run --headless --limit 1
```

Periksa report lokal di `output/`. Status yang diharapkan adalah
`DRY_RUN_READY`.

## 4. Jalankan Execute

```bash
uv run kingshot redeem --execute --limit 1
```

CLI menampilkan nama akun, Player ID yang dimasking, dan exact selected code.
Operator harus mengetik `EXECUTE` sebelum submit. Mode execute selalu headed;
kombinasi `--execute --headless` ditolak.

Urutan setiap kode:

```text
fill fields -> click Confirm -> wait modal -> read message -> map status -> dismiss modal
```

Proses berhenti jika memperoleh `RATE_LIMITED`, `VALIDATION_ERROR`, `UNKNOWN`,
atau `FAILED`. Status `SUCCESS`, `ALREADY_REDEEMED`, `EXPIRED`, dan `INVALID`
dapat dilanjutkan ke kode berikutnya jika limit lebih dari satu.

## 5. Periksa Report

Report disimpan sebagai `output/redeem-YYYYMMDD-HHMMSS.json`. Player ID
dimasking, tetapi nama akun, gift code, waktu, dan pesan modal masih dapat
mengandung informasi operasional. Perlakukan report sebagai data lokal dan
jangan mengunggahnya ke issue, chat publik, atau Git.

## Penggunaan File Kustom

```bash
uv run kingshot redeem \
  --account-file config/accounts.local.csv \
  --code-file data/gift_codes.csv \
  --output-dir output \
  --kingdom 1234 \
  --dry-run \
  --limit 1
```

## Checklist Sebelum Execute

1. Pastikan URL browser adalah halaman resmi Kingshot.
2. Pastikan Player ID yang dimasking merujuk akun yang benar.
3. Pastikan Kingdom benar.
4. Pastikan casing gift code tidak berubah.
5. Gunakan satu kode terlebih dahulu.
6. Hentikan jika muncul rate limit, validasi tidak dikenal, atau perubahan UI.

CLI tidak melakukan direct API call, signature reproduction, proxy rotation,
TLS impersonation, CAPTCHA bypass, atau anti-bot evasion.
