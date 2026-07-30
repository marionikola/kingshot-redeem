# Petunjuk Penggunaan

Dokumen ini adalah referensi utama instalasi, konfigurasi, dan perintah
Kingshot Redeemer.

## Instalasi

```bash
git clone https://github.com/marionikola/kingshot-redeem.git
cd kingshot-redeem
uv sync --group dev
uv run playwright install chromium
cp config/accounts.example.csv config/accounts.local.csv
```

Chromium hanya diunduh melalui perintah instalasi eksplisit. Menjalankan CLI
tidak mengunduh browser secara diam-diam.

## Konfigurasi Akun

Edit `config/accounts.local.csv`:

```csv
name,player_id,kingdom
primary,123456789,1234
```

| Kolom | Wajib | Aturan |
| --- | --- | --- |
| `name` | Tidak | Label lokal; jika kosong memakai Player ID. |
| `player_id` | Ya | 1-10 digit. |
| `kingdom` | Saat browser berjalan | 1-10 digit; dapat diberikan melalui opsi CLI. |

CLI versi ini memakai akun pertama pada CSV. Nilai contoh bersifat fiktif dan
file akun lokal tidak boleh di-commit.

## Konfigurasi Gift Code

File default adalah `data/gift_codes.csv`.

| Kolom | Keterangan |
| --- | --- |
| `gift_code` | Kode case-sensitive, 4-20 karakter ASCII alfanumerik. |
| `discovered_at` | Waktu penemuan dalam ISO 8601; opsional. |
| `expires_at` | Waktu kedaluwarsa dalam ISO 8601; opsional. |
| `source_url` | Referensi riset publik; opsional. |
| `enabled` | `true/1/yes` atau `false/0/no`; kosong berarti aktif. |

Validasi file:

```bash
uv run kingshot validate-codes
uv run kingshot validate-codes --code-file data/gift_codes.csv
```

## Referensi Perintah

### Dry-Run

```bash
uv run kingshot redeem --dry-run --limit 1
```

Tanpa `--execute`, perintah selalu dry-run. Gunakan `--headless` hanya jika
tidak perlu melihat browser:

```bash
uv run kingshot redeem --headless --limit 1
```

### Execute

```bash
uv run kingshot redeem --execute --limit 1
```

Mode ini menolak `--headless` dan menunggu konfirmasi exact `EXECUTE`.

### Manual Assist

```bash
uv run kingshot manual-assist
uv run kingshot manual-assist --kingdom 1234
```

Mode ini menggunakan `pbcopy` dan saat ini hanya didukung pada macOS.

### Opsi Redeem

| Opsi | Default | Fungsi |
| --- | --- | --- |
| `--account-file` | `config/accounts.local.csv` | CSV akun lokal. |
| `--code-file` | `data/gift_codes.csv` | CSV gift code. |
| `--output-dir` | `output` | Folder report lokal. |
| `--kingdom` | Nilai file/prompt | Override Kingdom. |
| `--limit` | Semua kode terpilih | Batasi jumlah kode; harus lebih dari nol. |
| `--headless` | Nonaktif | Hanya diperbolehkan untuk dry-run. |
| `--dry-run` | Aktif | Isi dan validasi form tanpa Confirm. |
| `--execute` | Nonaktif | Submit setelah konfirmasi terminal. |

Tampilkan help aktual kapan saja:

```bash
uv run kingshot --help
uv run kingshot redeem --help
```

## Report

Mode browser menulis report JSON ke `output/`. Player ID dimasking, tetapi
report tetap dianggap sensitif karena memuat nama akun, kode, waktu, dan pesan
modal. Folder tersebut diabaikan Git kecuali `.gitkeep`.

## Pengujian Lokal

```bash
uv run pytest -q
```

Test integrasi menggunakan halaman fixture lokal. Test tidak mengakses akun
atau melakukan redeem nyata.

## Troubleshooting

### File akun tidak ditemukan

Jalankan kembali:

```bash
cp config/accounts.example.csv config/accounts.local.csv
```

### Kingdom kosong

Isi kolom `kingdom`, gunakan `--kingdom`, atau masukkan nilainya saat prompt.

### Chromium belum tersedia

```bash
uv run playwright install chromium
```

### Kontrak halaman berubah

Hentikan eksekusi. Jangan memaksa selector atau beralih ke API privat. Periksa
halaman resmi secara manual dan perbarui test fixture sebelum mengubah kode.

### Rate limit atau status tidak dikenal

Hentikan proses, simpan report hanya secara lokal, dan jangan mencoba bypass,
proxy rotation, atau browser impersonation.
