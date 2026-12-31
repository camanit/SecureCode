# SecureCode — Hybrid DevSecOps & Code Health Toolkit (Multi-Bahasa)

Repositori ini berisi **Roadmap, Skrip Audit Polyglot, dan Paket Template Hybrid (Lokal/Desktop ↔ GitHub Actions Web-Based)** untuk mendeteksi dua hal sekaligus pada repositori lintas bahasa pemrograman:
1. **Kerentanan Keamanan:** Kebocoran *secret*, celah kode (SAST), dependensi rentan (SCA), *slopsquatting* kode AI, serta misconfiguration Docker/IaC.
2. **Codebase yang Tidak Berfungsi:** Gagal *compile/build*, error tipe/sintaks, *lockfile* hilang/tidak sinkron, *env* tidak sesuai `.env.example`, dan unit test gagal.

> **Catatan Arsitektur:** Seluruh workflow online berjalan langsung melalui **GitHub (Actions, Dependabot, Rulesets, Security Tab)** dan **Lokal (IDE, Pre-commit, CLI)**—tidak membutuhkan hosting Vercel untuk menjalankan sistem DevSecOps ini.

---

## Struktur Repositori

- [Roadmap DevSecOps & Code Health Multi-Bahasa.md](./Roadmap%20DevSecOps%20%26%20Code%20Health%20Multi-Bahasa.md) — Roadmap lengkap Fase 0–6 dengan pelacak status implementasi.
- [Catatan DepSecOps - SecureCode.md](./Catatan%20DepSecOps%20-%20SecureCode.md) — Catatan referensi awal konsep pertahanan berlapis & integrasi tool.
- [Panduan DevSecOps Monorepo Go & PHP Laravel V2.md](./Panduan%20DevSecOps%20Monorepo%20Go%20%26%20PHP%20Laravel%20V2.md) — Panduan V2 awal khusus monorepo Go & PHP Laravel.
- `scripts/` — Skrip audit Fase 0 lintas bahasa (`phase0_audit.py`, `phase0-audit.ps1`, `phase0-audit.sh`).
- `templates/`
  - `scorecard-baseline.md` — Template *Codebase Health Scorecard*.
  - [fase-1-lokal/](./templates/fase-1-lokal/README.md) — Pre-commit, Gitleaks, & rekomendasi ekstensi VS Code.
  - [fase-2-6-ci/](./templates/fase-2-6-ci/README.md) — Dependabot multi-ekosistem, aturan kustom `.semgrep/` + unit test, `Makefile`, GitHub Actions `Security & Quality Gate`, `weekly-deep-scan`, dan GitHub Ruleset JSON.

---

## Cara Cepat Menggunakan

### 1. Audit Awal (Fase 0) di Mesin Lokal
Jalankan skrip audit pada folder proyek target Anda:

**Windows (PowerShell):**
```powershell
.\scripts\phase0-audit.ps1 -Target "C:\path\ke\repo-proyek"
```

**Linux / macOS:**
```bash
./scripts/phase0-audit.sh /path/ke/repo-proyek
```

Output laporan akan dibuat sebagai `baseline-scorecard.md` dan `baseline-scorecard.json`.

### 2. Pasang Guardrails Lokal (Fase 1) & CI Gate (Fase 2–6) ke Repo Target
1. Salin isi [templates/fase-1-lokal/](./templates/fase-1-lokal/) dan [templates/fase-2-6-ci/](./templates/fase-2-6-ci/) ke root repositori target Anda.
2. Ikuti panduan di [templates/fase-1-lokal/README.md](./templates/fase-1-lokal/README.md) dan [templates/fase-2-6-ci/README.md](./templates/fase-2-6-ci/README.md).
3. Impor `ruleset-main-security-gate.json` pada **GitHub Settings → Rules → Rulesets** agar `Security & Quality Gate` wajib lolos sebelum *merge* ke `main`.
