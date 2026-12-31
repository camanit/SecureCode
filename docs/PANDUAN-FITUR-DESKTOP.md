# Panduan Lengkap Menu & Fitur — SecureCode Desktop (`SecureCodeAudit.exe`)

Dokumen ini menjelaskan fungsi setiap menu, tombol, alur kerja perbaikan (Offline & AI), penyimpanan API Key, dan cara mendistribusikan aplikasi desktop `SecureCodeAudit.exe`.

---

## 1. Bagian Atas & Target Audit

- **`Lang: ID` / `Lang: EN`:** Tombol di pojok kanan atas untuk mengganti bahasa antarmuka, catatan solusi offline, dan bahasa respons AI secara langsung antara **Bahasa Indonesia** dan **English** (pilihan tersimpan otomatis di `config.json`).
- **`Mode: ...` (Teks Biru) & Tombol `Atur AI / API Key`:** Membuka langsung tab pengaturan AI (`Pengaturan AI (Opsional)`).
- **Tombol `Laporan` & `Menu Perbaikan`:** Shortcut cepat menuju tab `Laporan Markdown` dan `Solusi & AI Fix`.
- **`Folder Repo / Proyek` (`Browse...`):** Pilih folder proyek atau monorepo yang ingin dipindai (lintas bahasa: Go, PHP/Laravel, JS/TS, Python, Rust, Java, .NET, Ruby, Docker, dll.).
- **`Folder Output Laporan` (`Browse...`):** Lokasi penyimpanan otomatis file `baseline-scorecard.md` dan `baseline-scorecard.json`.
- **`Quick Mode`:** Jika dicentang, melewati proses *compile/typecheck* yang berat agar scan manifest, *lockfile*, *env-parity*, konflik, dan pola secret selesai dalam hitungan detik.
- **`Run Audit`:** Menjalankan pemindaian penuh di latar belakang tanpa membuat jendela macet.
- **`Buka Scorecard (.md)`:** Aktif setelah audit selesai untuk membuka file laporan Markdown di editor default Windows.

---

## 2. Penjelasan 5 Tab Utama

### Tab 1 — `Codebase Health Scorecard`
Menampilkan daftar seluruh modul/service yang terdeteksi di folder target dengan 3 status:
- **Healthy (Hijau):** *Lockfile* lengkap, *env-parity* sinkron, dan kompilasi/typecheck lulus.
- **Remediation (Oranye):** Aplikasi masih berjalan, namun ada kekurangan kebersihan (mis. *lockfile* belum ada atau variabel env belum tertulis di `.env.example`).
- **Quarantined (Merah):** Terjadi kegagalan fatal (*syntax error*, gagal kompilasi, atau *typecheck* gagal).

### Tab 2 — `Global Checks & Tools`
Menampilkan pemeriksaan tingkat repositori & kesiapan CLI lokal:
- **Global Check:** `merge-conflicts`, `json-syntax`, `builtin-secret-scan`, serta hasil `gitleaks-baseline`, `semgrep-baseline`, dan `trivy-fs-baseline` (jika CLI terpasang).
- **Local CLI:** Status `Installed` atau `Missing` untuk `git`, `gitleaks`, `semgrep`, `trivy`, `osv-scanner`, `pre-commit`, `docker`, dan `actionlint`.

### Tab 3 — `Solusi & AI Fix`
Pusat pemecahan masalah dengan 2 lapisan:
1. **1-Click Safe Fix (Offline — Gratis, Tanpa API Key):**
   - **`Sync .env.example`:** Menambahkan variabel env yang ditemukan di kode tetapi belum ada di `.env.example` menggunakan nilai placeholder aman (otomatis membuat backup snapshot sebelum mengubah file).
   - **`Pasang Guardrails Hybrid`:** Menyalin template Fase 1–6 (`.pre-commit-config.yaml`, `.gitleaks.toml`, `.semgrep/`, `.github/workflows/`, `Makefile`, `ruleset-main-security-gate.json`) ke repo target tanpa menimpa file yang sudah ada.
   - **`Jalankan Package Audit Fix`:** Menjalankan `npm audit fix` (Node) atau `go mod tidy` (Go) secara aman dengan konfirmasi.
   - **`Rollback Backup Terakhir`:** Mengembalikan file terakhir ke kondisi sebelum diubah bila ingin membatalkan perbaikan.
2. **Daftar Temuan & Asisten AI (Opsional BYOK):**
   - Klik temuan di daftar sebelah kiri untuk melihat **Catatan Solusi Offline** di sebelah kanan.
   - Jika ingin meminta saran/patch dari AI: pilih file terkait melalui **`Pilih File...`** (opsional), lalu klik **`Analisis Solusi AI (BYOK)`**.
   - Jika AI menghasilkan perubahan kode, **Preview Patch (`Unified Diff`)** akan tampil dan tombol **`Terapkan Patch & Verifikasi`** menjadi aktif. Saat diklik, aplikasi otomatis membuat backup, menerapkan patch, lalu memverifikasi sintaks & Semgrep ulang.

### Tab 4 — `Laporan Markdown`
Menampilkan pratinjau utuh isi `baseline-scorecard.md` sehingga bisa langsung dibaca atau disalin tanpa membuka aplikasi lain.

### Tab 5 — `Pengaturan AI (Opsional)`
Mengatur apakah aplikasi berjalan sepenuhnya offline atau menggunakan AI:
- **`Mode Provider`:**
  - `none` — Mode Offline Playbook (tanpa API key, default).
  - `gemini` — Menggunakan Gemini API (BYOK).
  - `ollama` — Menggunakan AI lokal gratis & 100% offline via Ollama (`http://localhost:11434/v1`).
  - `openai_compatible` — Endpoint API lain yang kompatibel dengan format OpenAI Chat Completions.
- **`API Key (Opsional)`:** Input key tersembunyi (`****`) dengan tombol **`Tampilkan`** dan **`Paste`** dari clipboard.
- **`Model AI` & `Base URL`:** Nama model (mis. `gemini-2.5-flash` atau `qwen2.5-coder`) dan URL endpoint.
- **`Simpan Pengaturan` / `Test Koneksi AI` / `Pakai Mode Offline (Tanpa Key)`:** Menyimpan, menguji koneksi ke provider tanpa mengirim kode repo, atau mereset kembali ke mode offline.

---

## 3. Di Mana API Key & Data Aplikasi Disimpan?

API Key **tidak disimpan di Desktop** dan **tidak pernah ditulis ke dalam folder repo Git proyek** (sehingga aman dari risiko ikut ter-push ke GitHub).

Seluruh konfigurasi dan cadangan disimpan di folder profil pengguna sistem operasi:
- **Windows:** `%APPDATA%\SecureCode\` (biasanya `C:\Users\<Username>\AppData\Roaming\SecureCode\`)
- **Linux / macOS:** `~/.config/SecureCode/`

Isi folder tersebut:
- `config.json` — Menyimpan pilihan provider, model, base URL, dan API key lokal (format JSON; bisa dihapus kapan saja atau dikosongkan lewat tombol `Pakai Mode Offline`).
- `knowledge.json` — Cache memori lokal berisi ringkasan solusi yang berhasil diterapkan.
- `snapshots/` — Backup otomatis file sebelum diubah oleh *Sync `.env.example`* atau *Terapkan Patch* (untuk fitur *Rollback*).

> **Keamanan Tambahan:** Sebelum mengirim cuplikan kode ke AI eksternal, **Secret Redaction Guard** otomatis menyensor pola token, JWT, AWS key, private key, dan password.

---

## 4. Apakah Aplikasi Desktop Perlu Didistribusikan?

Tergantung kebutuhan penggunaan:
1. **Untuk Pemakaian Pribadi:** Tidak wajib didistribusikan. Cukup simpan `dist\SecureCodeAudit.exe` di PC Anda (atau buat shortcut ke Desktop/Start Menu). Jangan commit file `.exe` ke branch utama Git agar ukuran repositori tetap ringan.
2. **Untuk Dibagikan ke Tim atau Publik (Gratis via GitHub):**
   - Gunakan workflow [.github/workflows/build-windows-exe.yml](../.github/workflows/build-windows-exe.yml).
   - Setiap kali workflow dijalankan manual dari tab **GitHub Actions** (atau saat push tag versi seperti `v1.0.0`), GitHub Actions otomatis mem-build `SecureCodeAudit.exe` dan `SecureCodeAuditCLI.exe` lalu mempublikasikannya langsung ke halaman **GitHub Releases** (dan **Actions Artifacts**) sehingga siap diunduh siapa saja tanpa perlu menginstall Python.
