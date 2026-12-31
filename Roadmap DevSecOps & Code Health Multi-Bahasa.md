# Roadmap Implementasi DevSecOps & Code Health (Multi-Bahasa — V2)

Dokumen ini menyusun **roadmap bertahap** berdasarkan [Catatan DepSecOps - SecureCode.md](./Catatan%20DepSecOps%20-%20SecureCode.md) dan [Panduan DevSecOps Monorepo Go & PHP Laravel V2.md](./Panduan%20DevSecOps%20Monorepo%20Go%20%26%20PHP%20Laravel%20V2.md), diperluas dari sekadar **Go & PHP Laravel** menjadi standar **polyglot (semua bahasa pemrograman)** dengan dua pilar utama:

1. **Keamanan (Vulnerability Detection):** Mencegah kebocoran *secret*, celah kode (SAST), dependensi rentan & halusinasi *package* AI (SCA), serta misconfiguration IaC/Container.
2. **Fungsionalitas Codebase (Broken Code Detection):** Memastikan tidak ada *codebase* yang rusak, gagal *compile/build*, error tipe/sintaks, *env* tidak sinkron, migrasi DB patah, *dead code*, atau tes yang gagal sebelum masuk ke `main`.

---

## Status Progres Implementasi

> **Keterangan Tanda:**
> - `[x]` = **Selesai dibuat & diverifikasi** di toolkit workspace ini.
> - `[ ]` = **Menunggu eksekusi di mesin / repositori proyek nyata**.

| Fase | Nama Fase | Status Toolkit / Template | Status Penerapan di Repo Target | Artefak Terkait |
| :--- | :--- | :--- | :--- | :--- |
| **Fase 0** | Inventarisasi, Baseline Audit & Scorecard | ✅ **Selesai** | ⏳ Menunggu target repo | [phase0_audit.py](./scripts/phase0_audit.py), [phase0-audit.ps1](./scripts/phase0-audit.ps1), [phase0-audit.sh](./scripts/phase0-audit.sh), [scorecard-baseline.md](./templates/scorecard-baseline.md) |
| **Fase 1** | Guardrails Lokal, Pre-Commit & IDE | ✅ **Selesai** | ⏳ Install CLI lokal & copy ke repo | [.pre-commit-config.yaml](./templates/fase-1-lokal/.pre-commit-config.yaml), [.gitleaks.toml](./templates/fase-1-lokal/.gitleaks.toml), [extensions.json](./templates/fase-1-lokal/.vscode/extensions.json) |
| **Fase 2** | Universal SCA & Supply-Chain Hygiene | ✅ **Selesai** | ⏳ Copy & aktifkan di repo | [dependabot.yml](./templates/fase-2-6-ci/.github/dependabot.yml), job `sca-and-sbom` |
| **Fase 3** | Multi-Language SAST & Custom Rules | ✅ **Selesai** | ⏳ Jalankan `semgrep --test` di CI / lokal | [.semgrep/](./templates/fase-2-6-ci/.semgrep/) + unit tests |
| **Fase 4** | Deep Broken-Codebase Detector | ✅ **Selesai (Inti)** | ⏳ Sesuaikan DB migration / E2E app target | [Makefile](./templates/fase-2-6-ci/Makefile), `code-health-*` di workflow CI |
| **Fase 5** | Unified Security & Quality Gate & Ruleset | ✅ **Selesai** | ⏳ Import Ruleset di GitHub & (opsional) Dashboard | [security-and-quality-gate.yml](./templates/fase-2-6-ci/.github/workflows/security-and-quality-gate.yml), [ruleset-main-security-gate.json](./templates/fase-2-6-ci/ruleset-main-security-gate.json) |
| **Fase 6** | Container, SBOM & Weekly Deep Scan | ✅ **Selesai** | ⏳ Aktifkan di repo & pantau cron mingguan | [weekly-deep-scan.yml](./templates/fase-2-6-ci/.github/workflows/weekly-deep-scan.yml), [README.md](./templates/fase-2-6-ci/README.md) |

---

## Arsitektur Sistem Hybrid (Resmi: Lokal/Desktop ↔ Web-Based)

Roadmap ini menetapkan **sistem hybrid** sebagai standar operasional: pengecekan cepat berjalan di mesin **Lokal/Desktop** sebelum kode keluar dari laptop developer, lalu diverifikasi ulang secara mendalam dan dipantau di platform **Web-Based** (GitHub CI/CD & Web Dashboard). Keduanya membaca konfigurasi yang sama (`.semgrep/`, `.gitleaks.toml`, `Makefile`/`Taskfile`) agar tidak ada perbedaan hasil antara lokal dan CI.

```text
[1. LOKAL / DESKTOP (Shift-Left Cepat)]         [2. WEB-BASED (CI/CD & Dashboard Terpusat)]
  • IDE (Semgrep, Snyk, Strict Typecheck)  ───▶    • GitHub Actions (Full SAST, SCA, Build, Test)
  • Pre-Commit Hook (Gitleaks, Syntax)     git     • Ephemeral DB Migration & E2E Smoke Test
  • Local Runner (`make check` / CLI)      push    • Security & Quality Gate (Branch Protection)
                                                   • SARIF -> GitHub Security / DefectDojo / SonarQube
```

| Lapisan | Lokasi Eksekusi | Fokus Pemeriksaan | Kecepatan & Peran |
| :--- | :--- | :--- | :--- |
| **Lokal / Desktop** | Mesin Developer (IDE, Git Hook, CLI/Docker lokal) | *Secret scan* staged (`gitleaks`), *lint/syntax*, *strict typecheck*, aturan Semgrep lokal, & *unit test* modul yang diubah | **Hitungan detik** — mencegah kode rusak atau *secret* bocor masuk ke riwayat Git |
| **Web-Based (CI/CD)** | GitHub Actions / GitLab CI | *Full SAST* (Semgrep + CodeQL/Snyk), *SCA* (Trivy/OSV-Scanner), *build matrix*, *DB migration test*, *dead code*, *E2E smoke*, & *SBOM* | **Penjaga gerbang (`Gate`)** — wajib hijau sebelum PR boleh di-*merge* ke `main` |
| **Web-Based (Dashboard)** | GitHub Security Tab + opsional **DefectDojo / SonarQube** | Agregasi alert SARIF, *Codebase Health Scorecard*, lisensi, dan tren kerentanan lintas repo/bahasa | **Visibilitas tim** — satu panel web untuk memantau seluruh proyek (Web, API, Desktop, Mobile) |

- **Target Aplikasi yang Didukung:** Mencakup proyek **Web-based** (backend API, frontend SPA/SSR), **CLI/Microservice**, **IaC/Container**, hingga **Desktop & Mobile** (Electron, Tauri, .NET Desktop, C++, Flutter/Dart, Android/Kotlin).

---

## Ringkasan Peta Jalan (7 Fase: Fase 0 – Fase 6)

```text
[✅ Toolkit Siap] Fase 0: Inventarisasi, Baseline Audit & Health Scorecard
                     │  └─ Petakan repo/bahasa, cek baseline vuln & build, klasifikasi Healthy / Remediation / Quarantined
                     ▼
[✅ Toolkit Siap] Fase 1: Guardrails Lokal, Pre-Commit & Anti-Halusinasi AI (Shift-Left)
                     │  └─ Secret scan (Gitleaks), syntax/lint hook, .env parity check, ekstensi SAST di IDE
                     ▼
[✅ Toolkit Siap] Fase 2: Universal Dependency, Slopsquatting & Supply-Chain Hygiene (SCA)
                     │  └─ Dependabot multi-ekosistem, Trivy/OSV-Scanner/Snyk, validasi lockfile & eksistensi package
                     ▼
[✅ Toolkit Siap] Fase 3: Multi-Language SAST, Custom Rules & Unit Test Rules
                     │  └─ Semgrep (auto/OWASP + .semgrep/ kustom + semgrep --test), CodeQL/SonarQube
                     ▼
[✅ Toolkit Siap] Fase 4: Deep Broken-Codebase Detector (Build, DB Drift, Dead Code & E2E Smoke)
                     │  └─ Typecheck, lint, test, ephemeral DB migration test, env parity, dead code, & E2E/API contract
                     ▼
[✅ Toolkit Siap] Fase 5: Unified Security & Quality Gate, Web Dashboard & Auto-Remediation
                     │  └─ Path filter, Aggregator Gate, GitHub Ruleset, SARIF + DefectDojo/SonarQube, AI/Auto-PR fix
                     ▼
[✅ Toolkit Siap] Fase 6: Container, IaC, SBOM, License Compliance & Operasional Berkelanjutan
                        └─ Trivy image/IaC, SBOM (CycloneDX/SPDX), license gate, /health smoke, & cron deep scan mingguan
```

---

## Matriks Cakupan Multi-Bahasa (Security + Functionality)

| Ekosistem / Bahasa | Cek Codebase Berfungsi (Build, Type, Lint, Dead Code, Test) | SAST (Celah Kode) | SCA (Library & Anti-Slopsquatting) | Lockfile / Manifest Wajib |
| :--- | :--- | :--- | :--- | :--- |
| **Go** | `go vet ./...`, `golangci-lint`, `deadcode`, `go build ./...`, `go test -race ./...` | Semgrep (`p/golang` + `.semgrep/go-security.yml`), `gosec`, Snyk Code | Dependabot (`gomod`), `govulncheck`, Trivy / Snyk Go | `go.mod`, `go.sum` |
| **PHP / Laravel** | `php -l`, `phpstan` (level ketat + unused), `pint --test`, `php artisan test`, migration test | Semgrep (`p/php` + `.semgrep/laravel-security.yml`), Snyk Code | Dependabot (`composer`), `composer audit`, Trivy / Snyk | `composer.json`, `composer.lock` |
| **JS / TS (Web, Node, Electron)** | `tsc --noEmit`, `eslint`, `knip` (dead code), `npm run build`, `vitest`/`jest`, `playwright` | Semgrep (`p/javascript`, `p/typescript`), CodeQL, Snyk Code | Dependabot (`npm`), `npm audit`, Socket/Trivy/Snyk | `package.json`, `package-lock.json` / `pnpm-lock.yaml` |
| **Python (API, Script, AI/ML)** | `ruff check`, `mypy`/`pyright`, `vulture` (dead code), `python -m compileall`, `pytest` | Semgrep (`p/python`), `bandit`, CodeQL, Snyk Code | Dependabot (`pip`/`uv`), `pip-audit`, Trivy / OSV-Scanner | `pyproject.toml`, `uv.lock` / `poetry.lock` / `requirements.txt` |
| **Java / Kotlin (Spring, Android)** | `mvn test-compile` / `./gradlew check`, SpotBugs, detekt/ktlint, JUnit | Semgrep (`p/java`, `p/kotlin`), CodeQL, SonarQube | Dependabot (`maven`/`gradle`), Trivy / OWASP Dependency-Check | `pom.xml` / `build.gradle(.kts)` |
| **Rust (Backend, Tauri Desktop)** | `cargo check`, `cargo clippy -- -D warnings`, `cargo test` | Semgrep (`p/rust`), `cargo-geiger` | Dependabot (`cargo`), `cargo audit`, Trivy | `Cargo.toml`, `Cargo.lock` |
| **C# / .NET (API, Desktop WPF/MAUI)** | `dotnet restore --locked-mode`, `dotnet build`, `dotnet test` | Semgrep (`p/csharp`), SecurityCodeScan, CodeQL | Dependabot (`nuget`), `dotnet list package --vulnerable`, Trivy | `*.csproj`, `packages.lock.json` |
| **Ruby / Rails** | `bundle exec rubocop`, `bundle exec rspec` / `rails test` | Semgrep (`p/ruby`), `brakeman`, CodeQL | Dependabot (`bundler`), `bundle audit`, Trivy | `Gemfile`, `Gemfile.lock` |
| **Dart / Flutter (Mobile/Desktop)** | `dart analyze --fatal-infos`, `flutter test`, `flutter build` | Semgrep / MobSF | Dependabot (`pub`), `dart pub outdated` / OSV-Scanner | `pubspec.yaml`, `pubspec.lock` |
| **C / C++** | `cmake --build`, `-Wall -Wextra -Werror`, `ctest` | `cppcheck`, `clang-tidy`, CodeQL | Trivy / OSV-Scanner | `CMakeLists.txt`, lockfile manager |
| **Container, IaC & CI** | `docker build`, `terraform validate`, `kubeconform`, `actionlint` | Hadolint, Checkov, Semgrep (`p/dockerfile`, `p/terraform`) | Trivy (`fs` / `config` / `image`) | `Dockerfile`, `*.tf`, `.github/workflows/*.yml` |

---

## Detail Tahapan Pengerjaan (Roadmap)

### Fase 0 — Inventarisasi, Baseline Audit & Health Scorecard (`Toolkit Selesai ✅`)
**Tujuan:** Mengetahui kondisi riil seluruh *codebase* (aman vs rentan, berfungsi vs rusak) sebelum memasang *gate* ketat agar pipeline tidak langsung lumpuh oleh utang teknis lama.

- **Tugas:**
  - [x] Siapkan skrip audit otomatis lintas-bahasa ([phase0_audit.py](./scripts/phase0_audit.py), [phase0-audit.ps1](./scripts/phase0-audit.ps1), [phase0-audit.sh](./scripts/phase0-audit.sh)) untuk mendeteksi ekosistem, *lockfile*, *env-parity*, konflik, dan error compile/syntax.
  - [x] Siapkan template *Codebase Health Scorecard* ([scorecard-baseline.md](./templates/scorecard-baseline.md)) dengan status `Healthy`, `Remediation`, dan `Quarantined`.
  - [x] Verifikasi skrip Fase 0 pada skenario uji polyglot (`node-remediation`, `php-ok`, `py-broken`).
  - [ ] Jalankan `phase0-audit.ps1` / `phase0-audit.sh` pada repositori proyek nyata Anda untuk menghasilkan laporan *baseline* pertama dan mengisi *remediation backlog*.
- **Kriteria Selesai (DoD):**
  - [x] Skrip audit baseline & template scorecard siap pakai.
  - [ ] Laporan *baseline* keamanan & *Health Scorecard* dari repo proyek nyata terdokumentasi.

---

### Fase 1 — Guardrails Lokal, Pre-Commit & Anti-Halusinasi AI (`Toolkit Selesai ✅`)
**Tujuan:** Menangkap kebocoran *secret*, sintaks rusak, dan halusinasi kode AI langsung di komputer developer sebelum di-*commit*.

- **Tugas:**
  - [x] Buat template `.vscode/extensions.json` ([extensions.json](./templates/fase-1-lokal/.vscode/extensions.json)) untuk ekstensi SAST + *language server* multi-bahasa.
  - [x] Buat konfigurasi *pre-commit* ([.pre-commit-config.yaml](./templates/fase-1-lokal/.pre-commit-config.yaml)) & aturan Gitleaks ([.gitleaks.toml](./templates/fase-1-lokal/.gitleaks.toml)) serta panduan setup ([README.md](./templates/fase-1-lokal/README.md)).
  - [ ] Install CLI lokal yang masih missing di mesin developer (`gitleaks`, `pre-commit`, `semgrep`, `trivy`) dan jalankan `pre-commit install` di repo target.
  - [ ] Pastikan `.env.example` dan `.gitignore` di setiap repo target sudah sinkron.
- **Kriteria Selesai (DoD):**
  - [x] Template hook & konfigurasi lokal siap disalin ke repo target.
  - [ ] Commit berisi *secret*, sintaks error, atau *conflict marker* otomatis ditolak di mesin developer.

---

### Fase 2 — Universal Dependency, Slopsquatting & Supply-Chain Hygiene (`Toolkit Selesai ✅`)
**Tujuan:** Mengamankan dependensi di **semua bahasa** sekaligus mencegah serangan *slopsquatting* (AI menyarankan nama library palsu/typo yang didaftarkan penyerang).

- **Tugas:**
  - [x] Buat konfigurasi `.github/dependabot.yml` multi-ekosistem ([dependabot.yml](./templates/fase-2-6-ci/.github/dependabot.yml)).
  - [x] Tambahkan job `sca-and-sbom` menggunakan **Trivy** di workflow CI ([security-and-quality-gate.yml](./templates/fase-2-6-ci/.github/workflows/security-and-quality-gate.yml)) untuk scan CVE *High/Critical* dan cek deterministik *lockfile* per bahasa.
  - [ ] Sesuaikan path `directory` di `.github/dependabot.yml` jika struktur proyek berbentuk monorepo subfolder, lalu aktifkan Dependabot alerts di GitHub Settings.
  - [ ] Audit manual diff dependensi baru pada PR (atau tambahkan integrasi Socket.dev) untuk mencegah *package hallucination*.
- **Kriteria Selesai (DoD):**
  - [x] Template Dependabot & Trivy SCA multi-bahasa tersedia.
  - [ ] Dependabot aktif di repo target dan CI memblokir CVE *High/Critical* serta *lockfile* tidak sinkron.

---

### Fase 3 — Multi-Language SAST, Custom Rules & Unit Test Rules (`Toolkit Selesai ✅`)
**Tujuan:** Memperluas aturan Semgrep & SAST dari Panduan V2 agar mencakup seluruh bahasa dengan tingkat *false positive* rendah.

- **Tugas:**
  - [x] Modularisasi aturan kustom di `.semgrep/`: [secrets-jwt.yml](./templates/fase-2-6-ci/.semgrep/secrets-jwt.yml), [go-security.yml](./templates/fase-2-6-ci/.semgrep/go-security.yml), [laravel-security.yml](./templates/fase-2-6-ci/.semgrep/laravel-security.yml), [js-ts-security.yml](./templates/fase-2-6-ci/.semgrep/js-ts-security.yml), [python-security.yml](./templates/fase-2-6-ci/.semgrep/python-security.yml), dan [iac-docker-security.yml](./templates/fase-2-6-ci/.semgrep/iac-docker-security.yml).
  - [x] Lengkapi unit test `semgrep --test` (`// ruleid:` dan `// ok:`) untuk seluruh file aturan di `.semgrep/tests/`.
  - [x] Integrasikan ruleset resmi (`p/default`, `p/owasp-top-ten`, `p/secrets`) + ekspor SARIF ke GitHub Security pada job `semgrep-sast`.
  - [ ] Jalankan `semgrep --test` di CI (atau lokal setelah `semgrep` terpasang) dan tambahkan aturan kustom tambahan bila ada stack lain (Java/Rust/.NET/Mobile).
- **Kriteria Selesai (DoD):**
  - [x] Seluruh paket aturan `.semgrep/` beserta sampel unit test tersedia.
  - [ ] Seluruh aturan lulus `semgrep --test` dan hasil SARIF tampil di tab Security repo target.

---

### Fase 4 — Deep Broken-Codebase Detector (`Toolkit Inti Selesai ✅`)
**Tujuan:** Memastikan tidak ada *codebase* yang tampak aman tetapi **mati atau tidak berfungsi saat dijalankan**.

- **Tugas:**
  - [x] Sediakan kontrak seragam [Makefile](./templates/fase-2-6-ci/Makefile) (`audit`, `secrets`, `sast`, `sca`, `check`).
  - [x] Implementasikan **Env Parity Check** otomatis di [phase0_audit.py](./scripts/phase0_audit.py) (mendeteksi key env yang dipanggil di kode namun hilang dari `.env.example`).
  - [x] Sediakan job `code-health-*` di workflow CI untuk mengecek *compile/build*, linter, *typecheck*, dan *unit test* untuk Go, PHP/Laravel, JS/TS, Python, Rust, dan C#/.NET.
  - [ ] Tambahkan *ephemeral DB migration test* (Container Postgres/MySQL/SQLite), *dead code check* (`knip`/`deadcode`/`vulture`), dan *E2E smoke test* (`Hurl`/`Playwright`) sesuai arsitektur proyek target.
- **Kriteria Selesai (DoD):**
  - [x] Pengecekan *env-parity*, syntax/compile, build, dan unit test lintas bahasa siap dipakai.
  - [ ] Migrasi DB sementara, *dead code check*, dan smoke test berjalan di repo target.

---

### Fase 5 — Unified Security & Quality Gate, Web Dashboard & Auto-Remediation (`Toolkit Selesai ✅`)
**Tujuan:** Menyatukan seluruh hasil pemeriksaan **Keamanan (Fase 1–3)** dan **Fungsionalitas (Fase 4)** ke satu gerbang *branch protection*, dashboard web terpusat, dan alur perbaikan otomatis.

- **Tugas:**
  - [x] Buat workflow terpadu polyglot [security-and-quality-gate.yml](./templates/fase-2-6-ci/.github/workflows/security-and-quality-gate.yml) dengan auto-deteksi stack, SARIF upload, dan aggregator gate tunggal `Security & Quality Gate`.
  - [x] Buat template GitHub Branch Protection Ruleset ([ruleset-main-security-gate.json](./templates/fase-2-6-ci/ruleset-main-security-gate.json)) dan panduan pemasangan ([README.md](./templates/fase-2-6-ci/README.md)).
  - [ ] Salin paket CI ke repositori target lalu impor `ruleset-main-security-gate.json` pada branch `main` di GitHub Settings.
  - [ ] *(Opsional)* Hubungkan output SARIF ke **DefectDojo / SonarQube** untuk Web Dashboard lintas-repo, serta aktifkan **Dependabot Auto-Merge** & **AI PR Autofix**.
- **Kriteria Selesai (DoD):**
  - [x] Workflow *Security & Quality Gate* dan Ruleset JSON siap diimpor.
  - [ ] PR dengan kerentanan *High/Critical* atau *build/test* gagal otomatis terblokir di repo target.

---

### Fase 6 — Container, IaC, SBOM, License Compliance & Operasional Berkelanjutan (`Toolkit Selesai ✅`)
**Tujuan:** Menjamin keamanan hingga tahap rilis/infrastruktur serta menjaga proyek lama tetap terpantau.

- **Tugas:**
  - [x] Tambahkan job `docker-smoke-scan` di workflow utama untuk membuktikan `docker build` berhasil + scan image dengan Trivy.
  - [x] Tambahkan generasi **SBOM (CycloneDX)** otomatis (`sbom.cdx.json`) pada workflow utama dan mingguan.
  - [x] Buat workflow cron mingguan [weekly-deep-scan.yml](./templates/fase-2-6-ci/.github/workflows/weekly-deep-scan.yml) tanpa *path filter* untuk menangkap CVE baru pada kode lama.
  - [ ] *(Jika ada target Desktop/Mobile)* Tambahkan langkah verifikasi build artifact & signing (Electron/Tauri/Flutter/Android) serta cek lisensi ketat sesuai kebijakan proyek.
  - [ ] Review berkala setiap bulan: turunkan threshold dari `HIGH` ke `MEDIUM` setelah baseline bersih, dan audit ulang pengecualian `.gitleaks.toml` / `.semgrep/`.
- **Kriteria Selesai (DoD):**
  - [x] Workflow container scan, SBOM, dan weekly deep scan siap pakai.
  - [ ] Scan mingguan aktif berjalan di GitHub Actions dan SBOM rilis terarsip rapi.

---

## Pemetaan Evolusi dari Dokumen Sebelumnya

| Komponen di `Catatan` & `Panduan V2` | Kondisi Awal (V2) | Target Evolusi di Roadmap V2 Ini | Status |
| :--- | :--- | :--- | :--- |
| **Cakupan Bahasa & Target** | Hanya `services/go-api` & `apps/laravel` | **Semua bahasa** + mendukung target Web, API, CLI, Container/IaC, Desktop, & Mobile | ✅ Selesai di Toolkit |
| **Pemeriksaan Fungsional** | Belum ada (fokus hanya keamanan) | **Wajib di Fase 0, 1, 4, 5**: `lint`, `build/typecheck`, `env-parity`, `db-migration`, `dead-code`, `test`, & E2E smoke | ✅ Inti Selesai (DB/E2E per app) |
| **Proteksi Kode AI** | Pola Semgrep dasar (TLS, SQLi, JWT) | Ditambah **anti-slopsquatting** (strict lockfile) + **strict typecheck** + aturan JS/Python/Docker | ✅ Selesai di Toolkit |
| **Secret & SCA** | Gitleaks di `Catatan`, Snyk Go/Composer di `V2` | Gitleaks lokal+CI, Dependabot semua ekosistem, **Trivy** lintas bahasa, + **SBOM** | ✅ Selesai di Toolkit |
| **Visualisasi & Remediation** | Tab GitHub Security (SARIF) saja | SARIF + opsi **Web Dashboard terpusat** (DefectDojo/SonarQube) + **Auto-merge patch & AI Autofix** | ⏳ SARIF Selesai, Dashboard Opsional |
| **Branch Protection Gate** | `Security Gate (Branch Protection)` | **`Security & Quality Gate`** (Secret + SAST + SCA + Build/Lint/Test/Docker) | ✅ Selesai di Toolkit |

---

## Langkah Eksekusi Berikutnya (Di Repo Proyek Nyata)

Seluruh fondasi toolkit **Fase 0–6** sudah selesai dibuat di folder workspace ini. Yang tersisa (`[ ]`) adalah penerapan langsung ke repositori proyek nyata Anda:

1. **Install CLI Lokal (Sekali saja di mesin Anda):** `gitleaks`, `pre-commit`, `semgrep`, dan `trivy` (lihat [README Fase 1](./templates/fase-1-lokal/README.md)).
2. **Jalankan Audit Fase 0 di Repo Nyata:**
   ```powershell
   .\scripts\phase0-audit.ps1 -Target "C:\path\ke\repo-proyek-anda"
   ```
3. **Terapkan Paket Hybrid (`Fase 1–6`):** Salin isi [templates/fase-1-lokal](./templates/fase-1-lokal) dan [templates/fase-2-6-ci](./templates/fase-2-6-ci) ke repo target, lalu impor [ruleset-main-security-gate.json](./templates/fase-2-6-ci/ruleset-main-security-gate.json) di GitHub.
