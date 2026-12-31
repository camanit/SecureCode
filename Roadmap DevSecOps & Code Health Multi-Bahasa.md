# Roadmap Implementasi DevSecOps & Code Health (Multi-Bahasa — V2)

Dokumen ini menyusun **roadmap bertahap** berdasarkan [Panduan DevSecOps Monorepo Go & PHP Laravel V2.md](./Panduan%20DevSecOps%20Monorepo%20Go%20%26%20PHP%20Laravel%20V2.md), diperluas dari sekadar **Go & PHP Laravel** menjadi standar **polyglot (semua bahasa pemrograman)** dengan dua pilar utama:

1. **Keamanan (Vulnerability Detection):** Mencegah kebocoran *secret*, celah kode (SAST), dependensi rentan & halusinasi *package* AI (SCA), serta misconfiguration IaC/Container.
2. **Fungsionalitas Codebase (Broken Code Detection):** Memastikan tidak ada *codebase* yang rusak, gagal *compile/build*, error tipe/sintaks, *env* tidak sinkron, migrasi DB patah, *dead code*, atau tes yang gagal sebelum masuk ke `main`.

---

## Status Progres Implementasi

**Keterangan Tanda:**
- `[x]` / ✅ = **Sudah selesai & terverifikasi.**
- `[ ]` / ⏳ = **Belum dijalankan / menunggu tahap berikutnya.**

| Fase | Nama Fase | Status Toolkit / Template | Status Penerapan Lapangan | Artefak Terkait |
| :--- | :--- | :--- | :--- | :--- |
| **Fase 0** | Inventarisasi, Baseline Audit & Scorecard | ✅ **Selesai** | ✅ **Selesai** | [phase0_audit.py](./scripts/phase0_audit.py), [phase0-audit.ps1](./scripts/phase0-audit.ps1), [phase0-audit.sh](./scripts/phase0-audit.sh), [scorecard-baseline.md](./templates/scorecard-baseline.md) |
| **Fase 1** | Guardrails Lokal, Pre-Commit & IDE | ✅ **Selesai** | ✅ **Selesai (CLI & Hook terpasang)** | [.pre-commit-config.yaml](./templates/fase-1-lokal/.pre-commit-config.yaml), [.gitleaks.toml](./templates/fase-1-lokal/.gitleaks.toml), [extensions.json](./templates/fase-1-lokal/.vscode/extensions.json) |
| **Fase 2** | Universal SCA & Supply-Chain Hygiene | ✅ **Selesai** | 🟡 **Hampir Selesai** (Lokal 0 High/Critical; tunggu aktifkan Dependabot alerts di GitHub UI) | [dependabot.yml](./templates/fase-2-6-ci/.github/dependabot.yml), job `sca-and-sbom` |
| **Fase 3** | Multi-Language SAST & Custom Rules | ✅ **Selesai** | ✅ **Selesai (Test & Scan lokal 0 findings)** | [.semgrep/](./templates/fase-2-6-ci/.semgrep/) + unit tests |
| **Fase 4** | Deep Broken-Codebase Detector | ✅ **Selesai (Inti)** | 🟡 **Sebagian** (Typecheck/Build/Test lulus; DB container & E2E opsional) | [Makefile](./templates/fase-2-6-ci/Makefile), `code-health-*` di workflow CI |
| **Fase 5** | Unified Security & Quality Gate & Ruleset | ✅ **Selesai** | 🟡 **Hampir Selesai** (`SignalOS` sudah di-push; tinggal impor Ruleset di GitHub UI) | [security-and-quality-gate.yml](./templates/fase-2-6-ci/.github/workflows/security-and-quality-gate.yml), [ruleset-main-security-gate.json](./templates/fase-2-6-ci/ruleset-main-security-gate.json) |
| **Fase 6** | Container, SBOM & Weekly Deep Scan | ✅ **Selesai** | 🟡 **Berjalan Online** (Workflow sudah di-push; aktif di jadwal mingguan & review bulanan) | [weekly-deep-scan.yml](./templates/fase-2-6-ci/.github/workflows/weekly-deep-scan.yml), [README.md](./templates/fase-2-6-ci/README.md) |
| **Fase 7** | Intelligent Remediation & Optional AI Agent | ✅ **Selesai** | ✅ **Selesai di Desktop `.exe` & CLI** (Playbook Offline + 1-Click Safe Fix + BYOK Gemini/Ollama) | [remediation_engine.py](./scripts/remediation_engine.py), [remediate_cli.py](./scripts/remediate_cli.py), [securecode_gui.py](./scripts/securecode_gui.py) |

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

## Ringkasan Peta Jalan (8 Fase: Fase 0 – Fase 7)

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
                     │  └─ Trivy image/IaC, SBOM (CycloneDX/SPDX), license gate, /health smoke, & cron deep scan mingguan
                     ▼
[✅ Selesai]      Fase 7: Intelligent Remediation, Offline Playbook & Optional AI Agent (BYOK)
                        └─ Playbook offline + 1-click safe fix + opsional Gemini/Ollama (Desktop & CI) + verify-after-fix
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

### Fase 0 — Inventarisasi, Baseline Audit & Health Scorecard (`Selesai ✅`)
**Tujuan:** Mengetahui kondisi riil seluruh *codebase* (aman vs rentan, berfungsi vs rusak) sebelum memasang *gate* ketat agar pipeline tidak langsung lumpuh oleh utang teknis lama.

- **Tugas:**
  - [x] Siapkan skrip audit otomatis lintas-bahasa ([phase0_audit.py](./scripts/phase0_audit.py), [phase0-audit.ps1](./scripts/phase0-audit.ps1), [phase0-audit.sh](./scripts/phase0-audit.sh)) untuk mendeteksi ekosistem, *lockfile*, *env-parity*, konflik, dan error compile/syntax.
  - [x] Siapkan template *Codebase Health Scorecard* ([scorecard-baseline.md](./templates/scorecard-baseline.md)) dengan status `Healthy`, `Remediation`, dan `Quarantined`.
  - [x] Verifikasi skrip Fase 0 pada skenario uji polyglot (`node-remediation`, `php-ok`, `py-broken`).
  - [x] Jalankan `phase0-audit.ps1` pada repositori proyek nyata (monorepo `SignalOS`) untuk memvalidasi *lockfile*, `tsc --noEmit`, *env-parity*, dan menghasilkan laporan *baseline* pertama.
- **Kriteria Selesai (DoD):**
  - [x] Skrip audit baseline & template scorecard siap pakai.
  - [x] Audit *baseline* awal & *Health Scorecard* pada proyek target pertama selesai dijalankan.

---

### Fase 1 — Guardrails Lokal, Pre-Commit & Anti-Halusinasi AI (`Selesai ✅`)
**Tujuan:** Menangkap kebocoran *secret*, sintaks rusak, dan halusinasi kode AI langsung di komputer developer sebelum di-*commit*.

- **Tugas:**
  - [x] Buat template `.vscode/extensions.json` ([extensions.json](./templates/fase-1-lokal/.vscode/extensions.json)) untuk ekstensi SAST + *language server* multi-bahasa.
  - [x] Buat konfigurasi *pre-commit* ([.pre-commit-config.yaml](./templates/fase-1-lokal/.pre-commit-config.yaml)) & aturan Gitleaks ([.gitleaks.toml](./templates/fase-1-lokal/.gitleaks.toml)) serta panduan setup ([README.md](./templates/fase-1-lokal/README.md)).
  - [x] Install CLI lokal (`gitleaks`, `pre-commit`, `semgrep`, `trivy`) di mesin developer dan jalankan `pre-commit install` di repo target (`SignalOS`).
  - [x] Sinkronkan `.env.example` dan `.gitignore` di repo target (`SignalOS`) hingga `env-parity` & `gitleaks detect` bersih (`no leaks found`).
- **Kriteria Selesai (DoD):**
  - [x] Template hook & konfigurasi lokal siap dan terpasang di repo target pertama.
  - [x] Pemindaian lokal (`gitleaks`, `semgrep`, `env-parity`) berjalan aktif di mesin developer.

---

### Fase 2 — Universal Dependency, Slopsquatting & Supply-Chain Hygiene (`Toolkit Selesai, Penerapan Berjalan 🟡`)
**Tujuan:** Mengamankan dependensi di **semua bahasa** sekaligus mencegah serangan *slopsquatting* (AI menyarankan nama library palsu/typo yang didaftarkan penyerang).

- **Tugas:**
  - [x] Buat konfigurasi `.github/dependabot.yml` multi-ekosistem ([dependabot.yml](./templates/fase-2-6-ci/.github/dependabot.yml)) beserta `cooldown: 7 hari` anti-supply-chain-hijack.
  - [x] Tambahkan job `sca-and-sbom` menggunakan **Trivy** di workflow CI ([security-and-quality-gate.yml](./templates/fase-2-6-ci/.github/workflows/security-and-quality-gate.yml)) untuk scan CVE *High/Critical* dan cek deterministik *lockfile* per bahasa.
  - [x] Pasang `.github/dependabot.yml` ke repo target (`SignalOS`) dan bersihkan temuan CVE High/Critical hingga `trivy fs --severity HIGH,CRITICAL` = **0 temuan**.
  - [ ] Aktifkan Dependabot alerts di GitHub Settings setelah push dan audit diff dependensi baru pada tiap PR.
- **Kriteria Selesai (DoD):**
  - [x] Template Dependabot & Trivy SCA multi-bahasa tersedia dan teruji bersih (`0 High/Critical`) di repo target lokal.
  - [ ] Dependabot aktif berjalan online di GitHub repo target.

---

### Fase 3 — Multi-Language SAST, Custom Rules & Unit Test Rules (`Selesai ✅`)
**Tujuan:** Memperluas aturan Semgrep & SAST dari Panduan V2 agar mencakup seluruh bahasa dengan tingkat *false positive* rendah.

- **Tugas:**
  - [x] Modularisasi aturan kustom di `.semgrep/`: [secrets-jwt.yml](./templates/fase-2-6-ci/.semgrep/secrets-jwt.yml), [go-security.yml](./templates/fase-2-6-ci/.semgrep/go-security.yml), [laravel-security.yml](./templates/fase-2-6-ci/.semgrep/laravel-security.yml), [js-ts-security.yml](./templates/fase-2-6-ci/.semgrep/js-ts-security.yml), [python-security.yml](./templates/fase-2-6-ci/.semgrep/python-security.yml), dan [iac-docker-security.yml](./templates/fase-2-6-ci/.semgrep/iac-docker-security.yml).
  - [x] Lengkapi dan verifikasi unit test `semgrep --test` (`// ruleid:` dan `// ok:`) — seluruh aturan lulus (`go-security`, `iac-docker-security`, `js-ts-security`, `laravel-security`, `python-security`, `secrets-jwt`).
  - [x] Integrasikan ruleset resmi (`p/default`, `p/owasp-top-ten`, `p/secrets`) + ekspor SARIF/Artifact di workflow CI, jalankan scan Semgrep di `SignalOS`, dan selesaikan seluruh temuan hingga **0 blocking findings**.
  - [ ] *(Opsional jika ada repo baru)* Tambahkan aturan kustom tambahan bila ada stack lain (Java/Rust/.NET/Mobile).
- **Kriteria Selesai (DoD):**
  - [x] Seluruh paket aturan `.semgrep/` lulus `semgrep --test` dan scan SAST di repo target bersih (`0 findings`).

---

### Fase 4 — Deep Broken-Codebase Detector (`Toolkit Inti Selesai, Penerapan Berjalan 🟡`)
**Tujuan:** Memastikan tidak ada *codebase* yang tampak aman tetapi **mati atau tidak berfungsi saat dijalankan**.

- **Tugas:**
  - [x] Sediakan kontrak seragam [Makefile](./templates/fase-2-6-ci/Makefile) (`audit`, `secrets`, `sast`, `sca`, `check`).
  - [x] Implementasikan **Env Parity Check** otomatis di [phase0_audit.py](./scripts/phase0_audit.py) (mendeteksi key env yang dipanggil di kode namun hilang dari `.env.example`).
  - [x] Sediakan job `code-health-*` di workflow CI dan verifikasi penuh pada repo target (`SignalOS`: `typecheck`, `build` Next.js/API/Worker, `npm test` 18/18 lulus, serta syntax skrip migrasi DB lulus).
  - [ ] Tambahkan *ephemeral DB migration test* (Container Postgres/MySQL/SQLite), *dead code check* (`knip`/`deadcode`/`vulture`), dan *E2E smoke test* (`Hurl`/`Playwright`) di pipeline CI.
- **Kriteria Selesai (DoD):**
  - [x] Pengecekan *env-parity*, syntax/compile, build, dan unit test terverifikasi lulus di repo target.
  - [ ] Migrasi DB sementara, *dead code check*, dan smoke test berjalan di CI repo target.

---

### Fase 5 — Unified Security & Quality Gate, Web Dashboard & Auto-Remediation (`Toolkit Selesai, Hampir Selesai 🟡`)
**Tujuan:** Menyatukan seluruh hasil pemeriksaan **Keamanan (Fase 1–3)** dan **Fungsionalitas (Fase 4)** ke satu gerbang *branch protection*, dashboard web terpusat, dan alur perbaikan otomatis.

- **Tugas:**
  - [x] Buat workflow terpadu polyglot [security-and-quality-gate.yml](./templates/fase-2-6-ci/.github/workflows/security-and-quality-gate.yml) dengan auto-deteksi stack, SARIF upload, dan aggregator gate tunggal `Security & Quality Gate`.
  - [x] Buat template GitHub Branch Protection Ruleset ([ruleset-main-security-gate.json](./templates/fase-2-6-ci/ruleset-main-security-gate.json)) dan panduan pemasangan ([README.md](./templates/fase-2-6-ci/README.md)).
  - [x] Pasang workflow `Security & Quality Gate` (mode ramah repo Private) dan `ruleset-main-security-gate.json` ke folder repo target (`SignalOS`), lalu push ke GitHub (`4c693a1`).
  - [ ] Impor `ruleset-main-security-gate.json` pada branch `main` di **GitHub Settings → Rules → Rulesets** repo `SignalOS`.
  - [ ] *(Opsional)* Hubungkan output ke **DefectDojo / SonarQube** untuk Web Dashboard lintas-repo, serta aktifkan **Dependabot Auto-Merge** & **AI PR Autofix**.
- **Kriteria Selesai (DoD):**
  - [x] Workflow *Security & Quality Gate* aktif berjalan di GitHub repo target (`SignalOS`).
  - [ ] Ruleset diaktifkan di GitHub UI agar PR gagal otomatis terblokir.

---

### Fase 6 — Container, IaC, SBOM, License Compliance & Operasional Berkelanjutan (`Toolkit Selesai, Berjalan Online 🟡`)
**Tujuan:** Menjamin keamanan hingga tahap rilis/infrastruktur serta menjaga proyek lama tetap terpantau.

- **Tugas:**
  - [x] Tambahkan job `docker-smoke-scan` di workflow utama untuk membuktikan `docker build` berhasil + scan image dengan Trivy.
  - [x] Tambahkan generasi **SBOM (CycloneDX)** otomatis (`sbom.cdx.json`) pada workflow utama dan mingguan.
  - [x] Buat workflow cron mingguan [weekly-deep-scan.yml](./templates/fase-2-6-ci/.github/workflows/weekly-deep-scan.yml) tanpa *path filter*, pasang ke `SignalOS`, dan push ke GitHub.
  - [ ] *(Opsional jika ada target Desktop/Mobile)* Tambahkan langkah verifikasi build artifact & signing (Electron/Tauri/Flutter/Android) serta cek lisensi ketat sesuai kebijakan proyek.
  - [ ] Review berkala setiap bulan: turunkan threshold dari `HIGH` ke `MEDIUM` setelah baseline bersih, dan audit ulang pengecualian `.gitleaks.toml` / `.semgrep/`.
- **Kriteria Selesai (DoD):**
  - [x] Workflow container scan, SBOM, dan weekly deep scan siap pakai dan sudah ter-push ke repo target.
  - [ ] Hasil cron mingguan & arsip SBOM terpantau rutin di GitHub Actions.

---

### Fase 7 — Intelligent Remediation, Offline Playbook & Optional AI Auto-Fix Agent (`Selesai ✅`)
**Tujuan:** Mengubah hasil scan menjadi solusi konkret (catatan panduan langkah demi langkah maupun eksekusi perbaikan dengan persetujuan user) secara **fleksibel**: tetap berfungsi penuh **tanpa API key** untuk perbaikan deterministik, dan semakin cerdas bila pengguna mengaktifkan **API key AI opsional** baik di **Desktop (`.exe`)** maupun di **CLI / GitHub Actions**.

- **Arsitektur Pilihan Mode AI (Fleksibel di Desktop & Non-Desktop):**
  - **Mode Offline / Tanpa API Key (Default):** Tidak memakai AI eksternal; menggunakan *Deterministic Playbook* + *1-Click Safe Fix*.
  - **Mode Desktop (`.exe` GUI — BYOK):** User bebas mengisi API key **Gemini (`GEMINI_API_KEY`)**, OpenAI-compatible, atau menunjuk endpoint lokal **Ollama (`http://localhost:11434`, gratis & offline)**. Key disimpan aman di `%APPDATA%\SecureCode\` (di luar repo Git).
  - **Mode Non-Desktop (CLI & GitHub Actions):** Sama-sama opsional — bila `GEMINI_API_KEY` diset di environment lokal atau GitHub Repository Secrets, workflow/CLI (`remediate_cli.py --ai`) dapat menghasilkan ringkasan saran patch AI pada PR/Job Summary; bila kosong, pipeline tetap berjalan normal tanpa AI.

- **Tugas & Fitur Tambahan:**
  - [x] **Lapisan 1 — Offline Remediation Playbook & 1-Click Safe Fix (Tanpa API Key):**
    - Tab **"Solusi & AI Fix"** di [securecode_gui.py](./scripts/securecode_gui.py) (`SecureCodeAudit.exe`) dan [remediate_cli.py](./scripts/remediate_cli.py) menampilkan panduan perbaikan terstruktur untuk tiap temuan (`env-parity`, `missing lockfile`, `gitleaks`, syntax/compile error, & guardrails).
    - Tombol aman dengan dialog konfirmasi: **Sync `.env.example`**, **Pasang Guardrails Hybrid**, dan **Jalankan Package Audit Fix** (`npm audit fix` / `go mod tidy`).
  - [x] **Lapisan 2 — Optional AI Remediation Advisor (Gemini / OpenAI / Ollama):**
    - Pemanggilan REST API standar (`urllib.request`, zero-dependency) di [remediation_engine.py](./scripts/remediation_engine.py) untuk menghasilkan **Penjelasan**, **Langkah Perbaikan**, dan **Preview Patch (`Unified Diff`)** sebelum dieksekusi ke file.
  - [x] **Secret Redaction Guard (Proteksi Privasi Sebelum Kirim ke AI):**
    - Sensor/masking otomatis seluruh pola token, API key, JWT, private key, dan blok `.env` sebelum cuplikan kode dikirim ke API AI eksternal.
  - [x] **Auto-Snapshot & 1-Click Rollback:**
    - Cadangan otomatis tersimpan di `%APPDATA%\SecureCode\snapshots\` sebelum patch atau `.env.example` sync diterapkan agar user bisa *undo* dalam satu klik.
  - [x] **Closed-Loop Verify-After-Fix:**
    - Patch yang diterapkan otomatis memicu verifikasi sintaks & Semgrep pada file terkait sebelum menyimpan solusi.
  - [x] **Local Remediation Knowledge Memory:**
    - Pola solusi tersimpan di cache lokal `%APPDATA%\SecureCode\knowledge.json` agar temuan serupa mendapat catatan solusi instan.
- **Kriteria Selesai (DoD):**
  - [x] Tab solusi offline + 1-click safe fix berjalan di `SecureCodeAudit.exe` dan `remediate_cli.py` tanpa butuh API key.
  - [x] Mode BYOK (Gemini / Ollama / OpenAI-compatible) siap dipakai dengan *Secret Redaction*, *Preview Diff*, *Rollback*, dan *Verify-After-Fix*.

---

## Pemetaan Evolusi dari Dokumen Sebelumnya

| Komponen di `Panduan V2` | Kondisi Awal (V2) | Target Evolusi di Roadmap V2 Ini | Status |
| :--- | :--- | :--- | :--- |
| **Cakupan Bahasa & Target** | Hanya `services/go-api` & `apps/laravel` | **Semua bahasa** + mendukung target Web, API, CLI, Container/IaC, Desktop, & Mobile | ✅ Selesai di Toolkit |
| **Pemeriksaan Fungsional** | Belum ada (fokus hanya keamanan) | **Wajib di Fase 0, 1, 4, 5**: `lint`, `build/typecheck`, `env-parity`, `db-migration`, `dead-code`, `test`, & E2E smoke | ✅ Inti Selesai (DB/E2E per app) |
| **Proteksi Kode AI** | Pola Semgrep dasar (TLS, SQLi, JWT) | Ditambah **anti-slopsquatting** (strict lockfile) + **strict typecheck** + aturan JS/Python/Docker | ✅ Selesai di Toolkit |
| **Secret & SCA** | Snyk Go/Composer di `V2` | Gitleaks lokal+CI, Dependabot semua ekosistem, **Trivy** lintas bahasa, + **SBOM** | ✅ Selesai di Toolkit |
| **Visualisasi & Remediation** | Tab GitHub Security (SARIF) saja | SARIF + opsi **Web Dashboard terpusat** (DefectDojo/SonarQube) + **Auto-merge patch & AI Autofix** | ⏳ SARIF Selesai, Dashboard Opsional |
| **Branch Protection Gate** | `Security Gate (Branch Protection)` | **`Security & Quality Gate`** (Secret + SAST + SCA + Build/Lint/Test/Docker) | ✅ Selesai di Toolkit |

---

## Langkah Eksekusi Berikutnya

Toolkit di `SecureCode` dan penerapan inti di `SignalOS` sudah berjalan. Sisa item `[ ]` terbagi menjadi tiga kategori:

1. **Aksi 2 Klik di GitHub Web UI (Wajib untuk Mengunci Gate):**
   - Aktifkan **Dependabot alerts** di **Settings → Code security and analysis** repo `SignalOS`.
   - Impor [ruleset-main-security-gate.json](./templates/fase-2-6-ci/ruleset-main-security-gate.json) di **Settings → Rules → Rulesets** repo `SignalOS`.
2. **Peningkatan Lanjutan di Repo Target (Opsional, bisa ditambahkan kapan saja):**
   - Tambah cek **dead code** (`knip`), **ephemeral Postgres migration test** di CI, dan **E2E smoke test** (`Playwright`).
   - Tambah **DefectDojo / SonarQube** jika suatu saat butuh dashboard web terpusat lintas banyak repo.
3. **Menerapkan ke Repo Lain:** Gunakan [SecureCodeAudit.exe](./dist/SecureCodeAudit.exe) atau `.\scripts\phase0-audit.ps1` pada proyek lain (seperti `ZentyEpiVar` atau `NantaraSetup-Dist`), lalu salin isi [templates/fase-1-lokal](./templates/fase-1-lokal) dan [templates/fase-2-6-ci](./templates/fase-2-6-ci).
