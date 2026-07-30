# Kingshot Redeemer

Kingshot Redeemer adalah CLI Python untuk membantu penukaran gift code melalui
halaman resmi Kingshot Gift Code Center. Aplikasi menggunakan browser Chromium
melalui Playwright, memproses satu akun secara berurutan, dan menjadikan
`dry-run` sebagai mode default.

## Batas Keamanan

- Hanya membuka `https://ks-giftcode.centurygame.com/` secara default.
- Tidak memanggil API privat, membuat signature, memutar proxy, meniru TLS,
  melewati CAPTCHA, atau menghindari sistem anti-bot.
- Mode `dry-run` mengisi dan memvalidasi form tanpa menekan tombol Confirm.
- Mode `execute` wajib menggunakan browser terlihat dan konfirmasi terminal
  `EXECUTE`.
- Player ID, Kingdom, report, browser state, screenshot, trace, log, dan
  artefak Playwright hanya boleh berada di lokal.

Kode aplikasi dan test memang menggunakan dependency Playwright. Repository
publik tidak menyimpan output Playwright, authentication state, browser
profile, maupun hasil redeem lokal.

## Persyaratan

- Python 3.12 atau lebih baru.
- `uv` untuk environment dan dependency management.
- Chromium yang diinstal secara eksplisit melalui Playwright.
- `pbcopy` pada macOS jika menggunakan `manual-assist`.

## Instalasi

```bash
git clone https://github.com/marionikola/kingshot-redeem.git
cd kingshot-redeem
uv sync --group dev
uv run playwright install chromium
cp config/accounts.example.csv config/accounts.local.csv
```

Edit `config/accounts.local.csv` hanya di mesin lokal:

```csv
name,player_id,kingdom
primary,123456789,1234
```

Nilai contoh bersifat fiktif. File lokal tersebut sudah dilindungi oleh
`.gitignore` dan tidak boleh dipaksa masuk dengan `git add -f`.

## Mulai Menggunakan

Validasi seluruh gift code:

```bash
uv run kingshot validate-codes
```

Uji satu kode tanpa submit:

```bash
uv run kingshot redeem --dry-run --limit 1
```

Setelah akun, Kingdom, dan kode yang tampil sudah benar, jalankan satu kode:

```bash
uv run kingshot redeem --execute --limit 1
```

Eksekusi baru berjalan setelah operator mengetik `EXECUTE`. Gunakan
`--limit 1` untuk percobaan pertama.

Untuk alur clipboard manual pada macOS:

```bash
uv run kingshot manual-assist
```

## Gift Code

Sumber utama adalah `data/gift_codes.csv`. Casing dipertahankan persis;
baris invalid, duplicate, disabled, atau expired tidak dipilih. Daftar saat
ini memuat hasil riset per 2026-07-30. Ketersediaan kode tetap ditentukan oleh
respons resmi Kingshot.

## Dokumentasi

- `docs/USAGE.md`: instalasi, konfigurasi, opsi CLI, dan troubleshooting.
- `docs/redeem_how_to.md`: prosedur aman dry-run dan execute.
- `docs/manual_assist_how_to.md`: prosedur clipboard manual.
- `SECURITY.md`: kebijakan data lokal dan pemeriksaan sebelum push.

## Pengujian

```bash
uv run pytest -q
```

Test integrasi memakai fixture HTML lokal dan tidak melakukan redeem ke akun
nyata.
