# Kingshot Manual Assist How-To

Panduan ini memakai `kingshot_redeem_v4_manual_assist.py` untuk membantu redeem gift code secara manual. Script ini tidak login, tidak submit, dan tidak mengirim request ke API game.

## 1. Siapkan CSV gift code

File CSV dibaca dari:

```text
gift/gift_codes.csv
```

Format wajib:

```csv
gift_code
WEEKENDPLAN
VIP777
NOFOOLIN
```

Catatan:

- Header harus bernama `gift_code`.
- Code akan dinormalisasi menjadi huruf besar.
- Code kosong, mengandung spasi, format salah, atau duplikat akan ditandai sebagai skip.

## 2. Jalankan script manual assist

Dari folder project:

```bash
python3 kingshot_redeem_v4_manual_assist.py
```

Script akan:

1. membaca `gift/gift_codes.csv`,
2. memvalidasi semua code,
3. membuat report JSON di `hasil_redeem_v4_manual_assist.json`,
4. membuka clipboard helper interaktif.

## 3. Gunakan clipboard helper

Setelah checklist tampil, script akan menampilkan prompt seperti ini:

```text
Clipboard helper:
Tekan Enter untuk copy item berikutnya, atau ketik q lalu Enter untuk stop.
[1/11] Copy UID untuk LOGIN?
```

Alur per UID cycle:

1. Tekan `Enter` untuk copy UID satu kali.
2. Paste UID ke kolom Player ID di halaman resmi dan klik login/confirm sesuai flow web.
3. Setelah player sudah aktif di web, tekan `Enter` di terminal untuk copy gift code pertama.
4. Paste gift code ke kolom Gift Code.
5. Klik `Confirm` sendiri di browser.
6. Tekan `Enter` lagi untuk copy gift code berikutnya.
7. Ulangi sampai semua gift code untuk UID tersebut selesai.

Catatan: UID hanya dicopy satu kali di awal cycle, bukan setiap gift code.

Untuk berhenti kapan saja, ketik:

```text
q
```

lalu tekan `Enter`.

## 4. Buka halaman resmi

Buka halaman resmi Kingshot Gift Code Center di browser:

```text
https://ks-giftcode.centurygame.com/
```

Di halaman tersebut tersedia:

- kolom Player ID,
- kolom Gift Code,
- tombol Confirm.

Gunakan clipboard helper hanya untuk menyalin nilai. Submit tetap dilakukan manual oleh user.

## 5. Verifikasi cepat

Untuk memastikan script bisa membaca CSV dan keluar tanpa copy clipboard, jalankan:

```bash
printf 'q\n' | python3 kingshot_redeem_v4_manual_assist.py
```

Output yang diharapkan:

```text
Source     : CSV gift/gift_codes.csv
Valid      : <jumlah valid>
Invalid    : <jumlah invalid>
Clipboard helper dihentikan.
```

## 6. Batasan

- Script ini tidak mencoba bypass proteksi anti-bot.
- Script ini tidak melakukan redeem otomatis.
- Script ini tidak mengirim request ke server game.
- Jika ingin mengganti daftar gift code, edit `gift/gift_codes.csv` saja.
