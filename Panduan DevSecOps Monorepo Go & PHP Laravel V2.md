# **Panduan DevSecOps Monorepo Go & PHP Laravel (V2)**

Dokumen ini merapikan dan menyatukan seluruh materi DevSecOps untuk mitigasi kerentanan keamanan pada kode hasil AI di repositori monorepo **Go** (services/go-api) dan **PHP Laravel** (apps/laravel), sekaligus menghapus duplikasi bagian, blok YAML yang terpotong, dan ketidakkonsistenan nama *job* dari draf sebelumnya.

## **Daftar Isi**

> 1. Pendahuluan & Arsitektur Pertahanan Berlapis  
> 2. Perbandingan Alat SAST (Semgrep vs. Snyk Code vs. SonarQube)  
> 3. Struktur Folder Repositori Final  
> 4. Konfigurasi Dependabot (.github/dependabot.yml)  
> 5. Aturan Kustom Semgrep (Go, PHP Laravel, dan Secrets/JWT)  
> 6. Unit Test Semgrep (semgrep \--test)  
> 7. GitHub Actions Workflow Final (.github/workflows/snyk-monorepo.yml)  
> 8. GitHub Ruleset Branch Protection (ruleset-main-security-gate.json)  
> 9. Checklist Operasional & Troubleshooting CI

## **1\. Pendahuluan & Arsitektur Pertahanan Berlapis**

Kecepatan AI dalam menghasilkan kode tidak boleh mengorbankan keamanan aplikasi. Pendekatan paling efektif menggabungkan lima lapisan kontrol otomatis:

> * **SAST di Editor & CI:** Mendeteksi pola berbahaya seperti SQL injection, TLS insecure, dan *hardcoded secret*.  
> * **SCA / Dependency Scanning:** Memeriksa kerentanan pustaka pihak ketiga pada Go modules, Composer, dan npm.  
> * **Secret Scanning:** Mencegah kebocoran API key, token, atau kredensial sebelum masuk ke repositori.  
> * **Branch Protection Gate:** Memblokir *merge* ke main jika pemeriksaan keamanan gagal.  
> * **AI Code Review & SARIF Reporting:** Mengirim temuan terstruktur ke tab GitHub Security untuk triase tim.

## **2\. Perbandingan Alat SAST**

| Aspek | Semgrep | Snyk Code | SonarQube   |
| :---- | :---- | :---- | :---- |
| **Fokus Utama** | Pola kode spesifik & aturan kustom cepat | Keamanan kode \+ integrasi ekosistem Snyk | Kualitas kode (*bug*, *code smell*) & keamanan |
| **Kecepatan Scan** | Sangat cepat (hitungan detik) | Cepat (berbasis *cloud*/AI) | Sedang hingga lama (sering butuh *build*) |
| **Kustomisasi Aturan** | Sangat mudah (YAML & unit test bawaan) | Terbatas pada kebijakan/aturan Snyk | Menengah hingga kompleks |
| **Kemudahan Setup** | Ringan (CLI, Docker, CI) | Mudah (token \+ GitHub Action) | Lebih berat jika *self-hosted* |

## **3\. Struktur Folder Repositori Final**

`repo-root/`  
`├── .github/`  
`│   ├── dependabot.yml`  
`│   └── workflows/`  
`│       └── snyk-monorepo.yml`  
`├── .semgrep/`  
`│   ├── go-security.yml`  
`│   ├── laravel-security.yml`  
`│   ├── secrets-jwt.yml`  
`│   └── tests/`  
`│       ├── go-security/`  
`│       │   └── sample.go`  
`│       ├── laravel-security/`  
`│       │   └── sample.php`  
`│       └── secrets-jwt/`  
`│           ├── sample.go`  
`│           └── sample.py`  
`├── apps/`  
`│   └── laravel/`  
`├── services/`  
`│   └── go-api/`  
`└── ruleset-main-security-gate.json`

## **4\. Konfigurasi Dependabot (.github/dependabot.yml)**

`version: 2`  
`updates:`  
  `- package-ecosystem: "gomod"`  
    `directory: "/services/go-api"`  
    `schedule:`  
      `interval: "weekly"`  
    `open-pull-requests-limit: 10`  
    `groups:`  
      `go-minor-patch:`  
        `update-types:`  
          `- "minor"`  
          `- "patch"`

  `- package-ecosystem: "composer"`  
    `directory: "/apps/laravel"`  
    `schedule:`  
      `interval: "weekly"`  
    `open-pull-requests-limit: 10`  
    `groups:`  
      `laravel-dev:`  
        `dependency-type: "development"`

  `- package-ecosystem: "npm"`  
    `directory: "/apps/laravel"`  
    `schedule:`  
      `interval: "weekly"`  
    `open-pull-requests-limit: 5`

  `- package-ecosystem: "github-actions"`  
    `directory: "/"`  
    `schedule:`  
      `interval: "weekly"`

## **5\. Aturan Kustom Semgrep**

### **5.1 Go (.semgrep/go-security.yml)**

`rules:`  
  `- id: go-insecure-skip-verify`  
    `languages: [go]`  
    `severity: ERROR`  
    `message: "TLS InsecureSkipVerify diaktifkan; rentan MITM attack pada kode hasil AI."`  
    `pattern: |`  
      `&tls.Config{..., InsecureSkipVerify: true, ...}`

  `- id: go-sql-string-concat`  
    `languages: [go]`  
    `severity: ERROR`  
    `message: "Hindari konkatenasi string pada query SQL; gunakan parameterized query."`  
    `patterns:`  
      `- pattern-either:`  
          `- pattern: $DB.Query("..." + $VAR, ...)`  
          `- pattern: $DB.Exec("..." + $VAR, ...)`  
          `- pattern: $DB.Query(fmt.Sprintf("...", $VAR), ...)`  
          `- pattern: $DB.Exec(fmt.Sprintf("...", $VAR), ...)`

### **5.2 PHP Laravel (.semgrep/laravel-security.yml)**

`rules:`  
  `- id: laravel-db-raw-var`  
    `languages: [php]`  
    `severity: ERROR`  
    `message: "DB::raw menerima variabel langsung; gunakan bindings agar aman dari SQL injection."`  
    `patterns:`  
      `- pattern: DB::raw($VAR)`  
      `- pattern-not: DB::raw("...")`

  `- id: laravel-blade-unescaped-output`  
    `languages: [regex]`  
    `paths:`  
      `include:`  
        `- "*.blade.php"`  
    `severity: WARNING`  
    `message: "Output Blade unescaped terdeteksi; pastikan sudah disanitasi sebelum di-render."`  
    `pattern: '\{\!\!\s*\$[a-zA-Z0-9_>-]+\s*\!\!\}'`

### **5.3 Secrets & JWT (.semgrep/secrets-jwt.yml)**

`rules:`  
  `- id: hardcoded-api-key-or-token`  
    `languages: [generic]`  
    `severity: ERROR`  
    `message: "Terdeteksi kemungkinan hardcoded API key/token/secret."`  
    `paths:`  
      `exclude:`  
        `- "*.test.*"`  
        `- "*_test.go"`  
        `- "*.spec.*"`  
        `- "*.example"`  
        `- ".env*"`  
    `patterns:`  
      `- pattern-regex: '(?i)(api[_-]?key|secret[_-]?key|access[_-]?token|auth[_-]?token|client[_-]?secret|private[_-]?key)\s*[:=]\s*["\x27][A-Za-z0-9_\-\.\/+=]{16,}["\x27]'`  
      `- pattern-not-regex: '(?i)(changeme|example|dummy|placeholder|your[_-]?api[_-]?key|test[_-]?key|xxxx)'`

  `- id: hardcoded-jwt-token`  
    `languages: [generic]`  
    `severity: ERROR`  
    `message: "Terdeteksi JWT token di-hardcode di dalam kode."`  
    `paths:`  
      `exclude:`  
        `- "*.example"`  
        `- "fixtures/**"`  
    `pattern-regex: '\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b'`

  `- id: jwt-decode-without-verification-go`  
    `languages: [go]`  
    `severity: ERROR`  
    `message: "ParseUnverified pada JWT melewati validasi signature."`  
    `pattern: (jwt.NewParser()).ParseUnverified(...)`

  `- id: jwt-weak-hardcoded-hmac-secret`  
    `languages: [generic]`  
    `severity: WARNING`  
    `message: "Kunci HMAC/JWT menggunakan literal pendek atau umum."`  
    `patterns:`  
      `- pattern-regex: '(?i)(jwt[_-]?secret|signing[_-]?key|hmac[_-]?secret)\s*[:=]\s*["\x27](secret|supersecret|jwtsecret|changeme|123456|dev-secret)["\x27]'`

## **6\. Unit Test Semgrep (semgrep \--test)**

Jalankan pengujian aturan secara lokal sebelum membuka PR:

`semgrep --test --config .semgrep/go-security.yml .semgrep/tests/go-security`  
`semgrep --test --config .semgrep/laravel-security.yml .semgrep/tests/laravel-security`  
`semgrep --test --config .semgrep/secrets-jwt.yml .semgrep/tests/secrets-jwt`

## **7\. GitHub Actions Workflow Final (.github/workflows/snyk-monorepo.yml)**

`name: Snyk & Semgrep Security Scan (Monorepo)`

`on:`  
  `push:`  
    `branches: [ "main", "develop" ]`  
  `pull_request:`  
    `branches: [ "main" ]`

`permissions:`  
  `contents: read`

`jobs:`  
  `changes:`  
    `name: Detect Changed Paths`  
    `runs-on: ubuntu-latest`  
    `outputs:`  
      `go: ${{ steps.filter.outputs.go }}`  
      `laravel: ${{ steps.filter.outputs.laravel }}`  
      `semgrep: ${{ steps.filter.outputs.semgrep }}`  
      `workflow: ${{ steps.filter.outputs.workflow }}`  
    `steps:`  
      `- name: Checkout code`  
        `uses: actions/checkout@v4`

      `- name: Path filter`  
        `uses: dorny/paths-filter@v3`  
        `id: filter`  
        `with:`  
          `filters: |`  
            `go:`  
              `- 'services/go-api/**'`  
            `laravel:`  
              `- 'apps/laravel/**'`  
            `semgrep:`  
              `- '.semgrep/**'`  
            `workflow:`  
              `- '.github/workflows/**'`

  `semgrep-rule-test:`  
    `name: Semgrep Rule Tests`  
    `needs: changes`  
    `if: ${{ needs.changes.outputs.semgrep == 'true' || needs.changes.outputs.workflow == 'true' }}`  
    `runs-on: ubuntu-latest`  
    `container:`  
      `image: semgrep/semgrep`  
    `steps:`  
      `- name: Checkout code`  
        `uses: actions/checkout@v4`

      `- name: Test Go security rules`  
        `run: semgrep --test --config .semgrep/go-security.yml .semgrep/tests/go-security`

      `- name: Test Laravel security rules`  
        `run: semgrep --test --config .semgrep/laravel-security.yml .semgrep/tests/laravel-security`

      `- name: Test secrets & JWT rules`  
        `run: semgrep --test --config .semgrep/secrets-jwt.yml .semgrep/tests/secrets-jwt`

  `semgrep-go:`  
    `name: Semgrep Go Scan`  
    `needs:`  
      `- changes`  
      `- semgrep-rule-test`  
    `permissions:`  
      `contents: read`  
      `security-events: write`  
    `if: >-`  
      `always() &&`  
      `(needs.semgrep-rule-test.result == 'success' || needs.semgrep-rule-test.result == 'skipped') &&`  
      `(needs.changes.outputs.go == 'true' || needs.changes.outputs.semgrep == 'true' || needs.changes.outputs.workflow == 'true')`  
    `runs-on: ubuntu-latest`  
    `container:`  
      `image: semgrep/semgrep`  
    `steps:`  
      `- name: Checkout code`  
        `uses: actions/checkout@v4`

      `- name: Run Semgrep Go (SARIF)`  
        `run: |`  
          `semgrep scan \`  
            `--config .semgrep/go-security.yml \`  
            `--config .semgrep/secrets-jwt.yml \`  
            `--config p/golang \`  
            `--sarif \`  
            `--output semgrep-go.sarif \`  
            `--error \`  
            `services/go-api`

      `- name: Upload Go SARIF to GitHub Security`  
        `if: always()`  
        `uses: github/codeql-action/upload-sarif@v3`  
        `with:`  
          `sarif_file: semgrep-go.sarif`  
          `category: semgrep-go`

  `semgrep-laravel:`  
    `name: Semgrep Laravel Scan`  
    `needs:`  
      `- changes`  
      `- semgrep-rule-test`  
    `permissions:`  
      `contents: read`  
      `security-events: write`  
    `if: >-`  
      `always() &&`  
      `(needs.semgrep-rule-test.result == 'success' || needs.semgrep-rule-test.result == 'skipped') &&`  
      `(needs.changes.outputs.laravel == 'true' || needs.changes.outputs.semgrep == 'true' || needs.changes.outputs.workflow == 'true')`  
    `runs-on: ubuntu-latest`  
    `container:`  
      `image: semgrep/semgrep`  
    `steps:`  
      `- name: Checkout code`  
        `uses: actions/checkout@v4`

      `- name: Run Semgrep Laravel (SARIF)`  
        `run: |`  
          `semgrep scan \`  
            `--config .semgrep/laravel-security.yml \`  
            `--config .semgrep/secrets-jwt.yml \`  
            `--config p/php \`  
            `--sarif \`  
            `--output semgrep-laravel.sarif \`  
            `--error \`  
            `apps/laravel`

      `- name: Upload Laravel SARIF to GitHub Security`  
        `if: always()`  
        `uses: github/codeql-action/upload-sarif@v3`  
        `with:`  
          `sarif_file: semgrep-laravel.sarif`  
          `category: semgrep-laravel`

  `snyk-go:`  
    `name: Snyk Go (SCA)`  
    `needs: changes`  
    `if: ${{ needs.changes.outputs.go == 'true' || needs.changes.outputs.workflow == 'true' }}`  
    `runs-on: ubuntu-latest`  
    `defaults:`  
      `run:`  
        `working-directory: services/go-api`  
    `steps:`  
      `- name: Checkout code`  
        `uses: actions/checkout@v4`

      `- name: Setup Go`  
        `uses: actions/setup-go@v5`  
        `with:`  
          `go-version: "1.23"`  
          `cache-dependency-path: services/go-api/go.sum`

      `- name: Run Snyk Open Source (Go)`  
        `uses: snyk/actions/golang@master`  
        `env:`  
          `SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}`  
        `with:`  
          `args: --severity-threshold=high`

  `snyk-laravel:`  
    `name: Snyk Laravel (Composer SCA)`  
    `needs: changes`  
    `if: ${{ needs.changes.outputs.laravel == 'true' || needs.changes.outputs.workflow == 'true' }}`  
    `runs-on: ubuntu-latest`  
    `defaults:`  
      `run:`  
        `working-directory: apps/laravel`  
    `steps:`  
      `- name: Checkout code`  
        `uses: actions/checkout@v4`

      `- name: Setup PHP & Composer`  
        `uses: shivammathur/setup-php@v2`  
        `with:`  
          `php-version: "8.3"`  
          `tools: composer`  
          `coverage: none`

      `- name: Install dependencies (no dev)`  
        `run: composer install --no-interaction --prefer-dist --no-progress --no-dev`

      `- name: Run Snyk Open Source (Composer)`  
        `uses: snyk/actions/composer@master`  
        `env:`  
          `SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}`  
        `with:`  
          `args: --severity-threshold=high`

  `snyk-code:`  
    `name: Snyk Code (SAST)`  
    `needs: changes`  
    `if: ${{ needs.changes.outputs.go == 'true' || needs.changes.outputs.laravel == 'true' || needs.changes.outputs.workflow == 'true' }}`  
    `runs-on: ubuntu-latest`  
    `steps:`  
      `- name: Checkout code`  
        `uses: actions/checkout@v4`

      `- name: Install Snyk CLI`  
        `uses: snyk/actions/setup@master`

      `- name: Run Snyk Code Test`  
        `env:`  
          `SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}`  
        `run: snyk code test --severity-threshold=high`

  `security-gate:`  
    `name: Security Gate (Branch Protection)`  
    `runs-on: ubuntu-latest`  
    `if: always()`  
    `needs:`  
      `- changes`  
      `- semgrep-rule-test`  
      `- semgrep-go`  
      `- semgrep-laravel`  
      `- snyk-go`  
      `- snyk-laravel`  
      `- snyk-code`  
    `steps:`  
      `- name: Evaluate security checks`  
        `shell: bash`  
        `env:`  
          `CHANGES_RESULT: ${{ needs.changes.result }}`  
          `RULE_TEST_RESULT: ${{ needs.semgrep-rule-test.result }}`  
          `SEMGREP_GO_RESULT: ${{ needs.semgrep-go.result }}`  
          `SEMGREP_LARAVEL_RESULT: ${{ needs.semgrep-laravel.result }}`  
          `SNYK_GO_RESULT: ${{ needs.snyk-go.result }}`  
          `SNYK_LARAVEL_RESULT: ${{ needs.snyk-laravel.result }}`  
          `SNYK_CODE_RESULT: ${{ needs.snyk-code.result }}`  
        `run: |`  
          `set -euo pipefail`  
          `for status in \`  
            `"${CHANGES_RESULT}" \`  
            `"${RULE_TEST_RESULT}" \`  
            `"${SEMGREP_GO_RESULT}" \`  
            `"${SEMGREP_LARAVEL_RESULT}" \`  
            `"${SNYK_GO_RESULT}" \`  
            `"${SNYK_LARAVEL_RESULT}" \`  
            `"${SNYK_CODE_RESULT}"`  
          `do`  
            `case "${status}" in`  
              `success|skipped) ;;`  
              `*)`  
                `echo "::error::Security check failed with status: ${status}"`  
                `exit 1`  
                `;;`  
            `esac`  
          `done`

## **8\. GitHub Ruleset Branch Protection (ruleset-main-security-gate.json)**

`{`  
  `"name": "Protect main with Security Gate",`  
  `"target": "branch",`  
  `"enforcement": "active",`  
  `"conditions": {`  
    `"ref_name": {`  
      `"include": ["refs/heads/main"],`  
      `"exclude": []`  
    `}`  
  `},`  
  `"rules": [`  
    `{ "type": "deletion" },`  
    `{ "type": "non_fast_forward" },`  
    `{`  
      `"type": "pull_request",`  
      `"parameters": {`  
        `"required_approving_review_count": 1,`  
        `"dismiss_stale_reviews_on_push": true,`  
        `"require_code_owner_review": true,`  
        `"require_last_push_approval": false,`  
        `"required_review_thread_resolution": true`  
      `}`  
    `},`  
    `{`  
      `"type": "required_status_checks",`  
      `"parameters": {`  
        `"strict_required_status_checks_policy": true,`  
        `"do_not_enforce_on_create": false,`  
        `"required_status_checks": [`  
          `{ "context": "Security Gate (Branch Protection)" }`  
        `]`  
      `}`  
    `}`  
  `]`  
`}`

## **9\. Checklist Operasional & Troubleshooting CI**

| Kendala / Item | Penyebab / Cek Utama | Solusi   |
| :---- | :---- | :---- |
| **Security Gate tertahan** | Konteks Ruleset tidak sama dengan Security Gate (Branch Protection) | Samakan nama *status check* dan periksa log *job* changes |
| **Upload SARIF gagal (403)** | Kurang izin security-events: write | Tambahkan permissions.security-events: write pada semgrep-go & semgrep-laravel |
| **snyk-laravel gagal** | Dependensi privat atau composer.lock tidak sinkron | Sediakan kredensial via *secret* CI atau sinkronkan *lock file* |

