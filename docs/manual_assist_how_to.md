# Kingshot Manual Assist How-To

Manual assist adalah mode clipboard dari package yang didukung. Mode ini tidak menekan tombol redeem dan tidak memanggil API privat.

## Persiapan

```bash
uv sync --group dev
cp config/accounts.example.csv config/accounts.local.csv
uv run kingshot validate-codes
```

Isi `config/accounts.local.csv` dengan satu Player ID. Kingdom dapat disimpan secara lokal atau diberikan melalui `--kingdom`; file tersebut diabaikan oleh Git.

## Jalankan

```bash
uv run kingshot manual-assist
```

Jika Kingdom belum tersedia, CLI akan memintanya. Jawaban kosong menghentikan proses sebelum nilai apa pun digunakan untuk submit.

## Urutan operasi

Gunakan urutan berikut secara konsisten:

```text
PLAYER_ID -> KINGDOM -> GIFT_CODE -> manual Confirm -> read official modal -> next code
```

Untuk setiap prompt terminal:

1. Tekan `Enter` untuk menyalin nilai berikutnya ke clipboard.
2. Paste Player ID, Kingdom, lalu gift code ke field resmi yang sesuai.
3. Pastikan huruf besar/kecil gift code tidak berubah.
4. Klik Confirm secara manual di browser.
5. Baca dan tutup modal resmi sebelum melanjutkan ke kode berikutnya.
6. Ketik `q` untuk menghentikan clipboard helper.

## Batas keamanan

- Halaman resmi: `https://ks-giftcode.centurygame.com/`.
- Manual assist tidak menganggap klik sebagai hasil redeem.
- Status resmi hanya berasal dari modal halaman.
- Tidak ada direct API, signature reproduction, proxy rotation, CAPTCHA bypass, atau anti-bot evasion.
- Script lama berada di `legacy/` dan tidak lagi menjadi entry point yang didukung.
