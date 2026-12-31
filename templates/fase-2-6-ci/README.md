# Panduan Pemasangan Paket Hybrid Fase 2–6 (Web-Based CI/CD + Aturan SAST)

Folder ini berisi seluruh konfigurasi **Fase 2 sampai Fase 6** yang berpasangan dengan [templates/fase-1-lokal](../fase-1-lokal/README.md) dalam sistem **Hybrid**.

## Struktur Paket Siap Pakai

- `.github/dependabot.yml` — Pembaruan dependensi otomatis lintas bahasa (Go, PHP, JS/TS, Python, Rust, Java, .NET, Ruby, Docker, Actions).
- `.github/workflows/security-and-quality-gate.yml` — Workflow utama **polyglot** yang otomatis mendeteksi bahasa di repo lalu menjalankan:
  - `secret-scan` (Gitleaks full git history)
  - `semgrep-rule-test` & `semgrep-sast` (+ upload SARIF ke tab GitHub Security)
  - `sca-and-sbom` (Trivy vuln + misconfig + generate CycloneDX SBOM)
  - `code-health-*` (cek compile/build, linter, typecheck, & unit test per bahasa)
  - `docker-smoke-scan` (build Dockerfile + Trivy image scan)
  - `security-and-quality-gate` (aggregator gate tunggal untuk Branch Protection)
- `.github/workflows/weekly-deep-scan.yml` — Scan terjadwal mingguan tanpa *path filter* untuk menangkap CVE baru pada kode lama.
- `.semgrep/` — Aturan kustom untuk Go, Laravel, JS/TS, Python, Docker/IaC, dan Secrets/JWT beserta unit test `semgrep --test`.
- `Makefile` — Perintah seragam lokal (`make check`) yang memakai konfigurasi sama dengan CI.
- `ruleset-main-security-gate.json` — Template import GitHub Ruleset untuk mewajibkan status check **`Security & Quality Gate`**.

## Cara Pasang ke Repositori Target

1. Salin isi `templates/fase-1-lokal/` dan `templates/fase-2-6-ci/` ke root repositori target Anda (dan salin `scripts/phase0_audit.py` bila ingin memakai `make audit`).
2. Sesuaikan `directory` di `.github/dependabot.yml` jika project berada di subfolder monorepo (misalnya `/services/go-api`, `/apps/laravel`).
3. Commit dan push ke GitHub, lalu buka **Settings → Rules → Rulesets → New branch ruleset → Import a ruleset** dan pilih `ruleset-main-security-gate.json`.
4. Pastikan di **Settings → Code security and analysis**, fitur **Code scanning / Dependabot alerts** aktif (untuk repo publik gratis; untuk repo private org sesuaikan lisensi GHAS atau lihat hasil di job logs & artifact).
5. **Opsional Web Dashboard Terpusat:** Jika mengelola banyak repo, jadwalkan ekspor file `semgrep.sarif` / `trivy-results.sarif` ke **DefectDojo** API atau integrasikan **SonarQube** di langkah CI tambahan.
