# SecureCode — Hybrid DevSecOps & Code Health Toolkit (Multi-Bahasa)

Repositori ini berisi **Roadmap, Aplikasi Desktop Windows (`.exe`/GUI), Skrip Audit Polyglot, dan Paket Template Hybrid (Lokal/Desktop ↔ GitHub Actions Web-Based)** untuk mendeteksi dua hal sekaligus pada repositori lintas bahasa pemrograman:
1. **Kerentanan Keamanan:** Kebocoran *secret*, celah kode (SAST), dependensi rentan (SCA), *slopsquatting* kode AI, serta misconfiguration Docker/IaC.
2. **Codebase yang Tidak Berfungsi:** Gagal *compile/build*, error tipe/sintaks, *lockfile* hilang/tidak sinkron, *env* tidak sesuai `.env.example`, dan unit test gagal.

> **Catatan Arsitektur:** Seluruh workflow online berjalan langsung melalui **GitHub (Actions, Dependabot, Rulesets, Security Tab)**, sedangkan penggunaan pribadi di laptop/PC bisa lewat **Desktop GUI (`.exe`)** atau **CLI** — tanpa memerlukan Vercel.

---

## Struktur Repositori

- [Roadmap DevSecOps & Code Health Multi-Bahasa.md](./Roadmap%20DevSecOps%20%26%20Code%20Health%20Multi-Bahasa.md) — Roadmap lengkap Fase 0–7 dengan pelacak status implementasi.
- [Panduan Lengkap Menu & Fitur Desktop](./docs/PANDUAN-FITUR-DESKTOP.md) — Penjelasan detail seluruh tab, tombol 1-Click Fix, penyimpanan API Key (`%APPDATA%\SecureCode\`), dan distribusi `.exe`.
- [Panduan DevSecOps Monorepo Go & PHP Laravel V2.md](./Panduan%20DevSecOps%20Monorepo%20Go%20%26%20PHP%20Laravel%20V2.md) — Panduan V2 awal khusus monorepo Go & PHP Laravel.
- `scripts/`
  - `securecode_gui.py` — Aplikasi Desktop GUI (Tkinter) untuk audit, playbook solusi offline, 1-click safe fix, & asisten AI opsional (BYOK Gemini/Ollama).
  - `remediation_engine.py` — Mesin solusi Fase 7 (Secret Redaction, Env-Parity Sync, Snapshot/Rollback, Verify-After-Fix, BYOK AI).
  - `remediate_cli.py` — Runner CLI / CI untuk membuat `remediation-playbook.md` (dengan atau tanpa `--ai`).
  - `build-exe.ps1` — Script build otomatis untuk membungkus aplikasi desktop menjadi `SecureCodeAudit.exe` (PyInstaller).
  - `phase0_audit.py` — Engine audit polyglot lintas bahasa (Fase 0).
  - `phase0-audit.ps1` / `phase0-audit.sh` — Wrapper CLI untuk PowerShell & Bash.
- `.github/workflows/`
  - `verify-toolkit.yml` — Verifikasi otomatis skrip & seluruh aturan `.semgrep/`.
  - `build-windows-exe.yml` — Build otomatis `SecureCodeAudit.exe` via GitHub Actions (manual / tag `v*`).
- `templates/`
  - `scorecard-baseline.md` — Template *Codebase Health Scorecard*.
  - [fase-1-lokal/](./templates/fase-1-lokal/README.md) — Pre-commit, Gitleaks, & rekomendasi ekstensi VS Code.
  - [fase-2-6-ci/](./templates/fase-2-6-ci/README.md) — Dependabot multi-ekosistem, aturan kustom `.semgrep/` + unit test, `Makefile`, GitHub Actions `Security & Quality Gate`, `weekly-deep-scan`, dan GitHub Ruleset JSON.

---

## Panduan Menjalankan

### Cara 1: Pakai Desktop App Windows (`.exe` — Untuk Penggunaan Pribadi)

Cocok jika ingin menjalankan audit dengan antarmuka grafis tanpa mengetik perintah terminal berulang kali:

1. **Build file `.exe` sendiri di Windows** (butuh Python 3 + PyInstaller; `build-exe.ps1` akan menginstall PyInstaller otomatis bila belum ada):
   ```powershell
   .\scripts\build-exe.ps1
   ```
   *(Opsional: tambahkan `-IncludeCli` bila ingin sekalian membuat `SecureCodeAuditCLI.exe`).*
2. Buka file hasil build di `dist\SecureCodeAudit.exe` (bisa langsung di-double-click, bahkan di PC tanpa Python).
3. Klik **Browse...** untuk memilih folder repo/proyek yang ingin dicek, lalu klik **Run Audit**.
4. Lihat status tiap bahasa (`Healthy` / `Remediation` / `Quarantined`), *Global Checks*, tab **Solusi & AI Fix**, serta laporan lengkap `baseline-scorecard.md`.
5. Baca panduan detail seluruh menu, penyimpanan API Key (`%APPDATA%\SecureCode\config.json`), dan distribusi `.exe` di [Panduan Lengkap Menu & Fitur Desktop](./docs/PANDUAN-FITUR-DESKTOP.md).

> **Alternatif tanpa build `.exe`:** Langsung jalankan versi Python GUI dengan `python .\scripts\securecode_gui.py`, atau unduh artifact `SecureCode-Windows-EXE` dari tab **GitHub Actions → Build Windows Desktop EXE** (tidak perlu commit file `.exe` ke branch utama).

---

### Cara 2: Pakai CLI (PowerShell / Bash)

Jalankan skrip audit pada folder proyek target Anda:

**Windows (PowerShell):**
```powershell
.\scripts\phase0-audit.ps1 -Target "C:\path\ke\repo-proyek"
```

**Linux / macOS:**
```bash
./scripts/phase0-audit.sh /path/ke/repo-proyek
```

*(Tambahkan `--quick` / `-Quick` untuk mode cepat tanpa menjalankan compile/test).*

---

### Cara 3: Pasang Guardrails Lokal & CI Online ke Repo Target (Hybrid)

1. *(Opsional di lokal)* Install CLI pendukung (`gitleaks`, `semgrep`, `trivy`, `pre-commit`) sesuai [README Fase 1](./templates/fase-1-lokal/README.md) agar aplikasi Desktop/CLI dan *git hook* lokal mendapat hasil pemindaian penuh.
2. Salin isi [templates/fase-1-lokal/](./templates/fase-1-lokal/) dan [templates/fase-2-6-ci/](./templates/fase-2-6-ci/) ke root repositori target Anda.
3. Aktifkan git hook di repo target:
   ```bash
   pre-commit install
   ```
4. Commit dan push ke GitHub, lalu impor `ruleset-main-security-gate.json` pada **GitHub Settings → Rules → Rulesets** agar `Security & Quality Gate` wajib lolos sebelum *merge* ke `main`.
