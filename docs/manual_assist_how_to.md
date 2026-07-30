# Panduan Manual Assist

`manual-assist` adalah helper clipboard untuk macOS. Perintah ini tidak membuka
browser, tidak menekan tombol redeem, tidak membuat report, dan tidak memanggil
API privat. Operator tetap melakukan paste, pemeriksaan, dan Confirm secara
manual pada halaman resmi.

## Persyaratan

- Setup project sudah selesai sesuai `docs/USAGE.md`.
- `config/accounts.local.csv` berisi satu akun lokal.
- Perintah `pbcopy` tersedia; implementasi saat ini ditujukan untuk macOS.
- Halaman resmi dibuka sendiri oleh operator:
  `https://ks-giftcode.centurygame.com/`.

## Persiapan

```bash
uv sync --group dev
cp config/accounts.example.csv config/accounts.local.csv
uv run kingshot validate-codes
```

Kingdom dapat disimpan di file lokal atau diberikan saat menjalankan perintah:

```bash
uv run kingshot manual-assist --kingdom 1234
```

## Jalankan

```bash
uv run kingshot manual-assist
```

Urutan nilai yang disalin:

```text
PLAYER_ID -> KINGDOM -> GIFT_CODE -> GIFT_CODE berikutnya
```

Untuk setiap prompt terminal:

1. Tekan `Enter` untuk menyalin nilai berikutnya.
2. Paste nilai ke field resmi yang sesuai.
3. Periksa Player ID, Kingdom, dan casing gift code.
4. Klik Confirm secara manual.
5. Baca dan tutup modal resmi sebelum meminta kode berikutnya.
6. Ketik `q` untuk menghentikan helper.

Jika Kingdom belum tersedia, CLI meminta input. Jawaban kosong menghentikan
proses sebelum nilai digunakan.

## Keamanan Clipboard

Clipboard dapat dibaca aplikasi lain pada mesin yang sama. Setelah selesai,
bersihkan clipboard:

```bash
printf '' | pbcopy
```

Jangan menyalin output terminal atau isi `config/accounts.local.csv` ke issue,
chat publik, screenshot, atau repository. Status redeem hanya boleh disimpulkan
dari modal resmi yang dilihat operator.
