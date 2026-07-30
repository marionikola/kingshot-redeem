# Kebijakan Keamanan

Repository ini bersifat publik. Hanya source code aktif, test sintetis,
konfigurasi contoh fiktif, metadata gift-code publik, dan dokumentasi
operasional yang boleh dipublikasikan.

## Data yang Wajib Tetap Lokal

- Player ID, Kingdom, nama akun nyata, atau daftar akun lokal.
- `.env`, token, password, API key, cookie, dan credential cloud.
- Playwright authentication/storage state, browser profile, screenshot, trace,
  HAR, video, report, log, dan hasil test browser.
- Report redeem di `output/`, walaupun Player ID sudah dimasking.
- Script eksperimen, implementasi legacy, agent plan, dan recovery bundle.

Dependency Playwright, source browser driver, dan test fixture sintetis boleh
dipublikasikan. Artefak yang dihasilkan Playwright tidak boleh dipublikasikan.

## Perlindungan Repository

- `.gitignore` menolak pola credential, akun lokal, browser state, report,
  database, backup, agent metadata, dan artefak Playwright.
- Hook pre-push lokal hanya mengizinkan publikasi `main` dan memeriksa Player ID
  lokal terhadap objek yang akan didorong.
- GitHub Secret Scanning dan Push Protection aktif pada repository publik.
- Branch backup dan recovery bundle tidak boleh didorong ke remote mana pun.

`.gitignore` tidak melindungi file yang sudah pernah dilacak atau file yang
dipaksa dengan `git add -f`. Selalu audit staged files sebelum commit.

## Pemeriksaan Sebelum Push

```bash
git status --short
git diff --cached --check
git diff --cached --name-only
git ls-files | rg -i '(playwright-report|test-results|storage-state|cookies|screenshots|traces|legacy|superpowers)'
trufflehog git "file://$PWD" \
  --branch main \
  --skip-additional-refs \
  --no-update \
  --no-verification
```

Perintah `git ls-files` tidak boleh menghasilkan artefak yang dilarang. Nama
dependency atau source file yang secara sah menggunakan Playwright bukan
artefak sensitif.

## Penanganan Insiden

Jika credential atau data akun pernah ter-commit:

1. Cabut atau rotasi credential terlebih dahulu.
2. Hentikan push tambahan.
3. Hapus data dari seluruh history, bukan hanya commit terbaru.
4. Force-push hanya ref yang sudah diaudit dengan `--force-with-lease`.
5. Audit ulang seluruh branch dan tag remote.
6. Anggap clone atau fork lama masih memiliki salinan data.

Jangan mempublikasikan nilai sensitif ke issue saat melaporkan insiden. Gunakan
deskripsi teredaksi dan koordinasikan secara privat dengan pemilik repository.
