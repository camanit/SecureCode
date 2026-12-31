Solusi paling efektif saat ini bukan cuma satu alat ajaib, melainkan menggabungkan beberapa lapis sistem otomatis ke dalam alur kerja *coding*:

* **Pemindai kode otomatis (SAST) di dalam editor:** Alat seperti **Semgrep**, **Snyk Code**, atau **SonarQube** bisa langsung terpasang di VS Code. Begitu AI selesai *generate* kode dan kamu *save*, sistem ini langsung ngasih garis merah dan saran perbaikan kalau ada celah keamanan.  
* **Pengecekan pustaka pihak ketiga (SCA):** AI sering menyarankan *library* atau *package* lama yang sudah punya celah keamanan. Sistem seperti **Dependabot**, **Snyk Open Source**, atau **Trivy** otomatis mengecek apakah dependensi yang dipakai aman atau perlu di-*update*.  
* **Penjaga rahasia (Secret Scanning):** Untuk mencegah AI atau developer nggak sengaja menaruh API key atau password langsung di dalam kode, alat seperti **Gitleaks** atau **GitGuardian** akan memblokir *commit* tersebut sebelum naik ke repositori.  
* **Gerbang otomatis di pipeline (CI/CD):** Semua pemindaian di atas dipasang di GitHub Actions atau GitLab CI. Jadi, sebagus atau secepat apa pun AI bikin kode, kode itu **nggak akan bisa masuk ke produksi** sebelum lulus tes keamanan otomatis.  
* **AI untuk melawan AI (AI Code Review):** Sudah mulai banyak sistem seperti **CodeRabbit** atau **GitHub Copilot Autofix** yang tugasnya khusus melakukan *review* keamanan pada *Pull Request*, sekaligus menawarkan *patch* perbaikan instan dengan satu klik.

Pasang kombinasi **Snyk/Semgrep** di lokal ditambah **GitHub Advanced Security** (atau Dependabot) di repositori. Dengan begitu, kecepatan AI tetap dapat, tapi kualitas keamanannya tetap terjaga. 

**Perbandingan SAST: Semgrep vs. Snyk Code vs. SonarQube**

| Fitur / Aspek | Semgrep | Snyk Code | SonarQube |
| :---- | :---- | :---- | :---- |
| **Fokus Utama** | Pola kode spesifik dan cepat | Keamanan kode \+ dependensi | Kualitas kode (*bug*, *code smell*) & keamanan |
| **Kecepatan Scan** | Sangat cepat (hitungan detik) | Cepat (berbasis AI/cloud) | Sedang–lama (perlu *build* penuh untuk beberapa bahasa) |
| **Kustomisasi Aturan** | Sangat mudah (sintaks mirip kode asli) | Terbatas (mengandalkan *rule* bawaan Snyk) | Bisa, tapi agak kompleks |
| **Kemudahan Setup** | Sangat ringan (bisa lokal/CLI tanpa server) | Mudah (tinggal *login* & pasang ekstensi VS Code) | Cukup berat (versi self-hosted butuh server/Docker) |
| **Cocok Untuk** | Tim/individu yang butuh *feedback* instan & *custom rule* untuk pola AI | Proyek modern yang ingin satu atap (SAST \+ SCA) | Tim menengah–besar yang mengutamakan standar kualitas & *technical debt* |

Untuk menambal celah dari kode hasil AI, **Semgrep** paling enak buat bikin aturan cepat dan ringan, sedangkan **Snyk** unggul kalau kamu sekalian mau ngecek keamanan *library*/dependensi pihak ketiga.

**Panduan Setup Security Scanning Otomatis di GitHub Actions**

Setup ini memakai kombinasi **Semgrep** (cek celah kode) dan **Gitleaks** (cek *API key*/rahasia bocor) setiap kali ada *push* atau *Pull Request*.

1. **Buat folder workflow di proyekmu.** Di dalam repositori, buat jalur folder .github/workflows/.  
2. **Buat file konfigurasi.** Buat file baru bernama security-scan.yml di dalam folder tersebut.  
3. **Isi dengan skrip berikut:**

name: AI Code Security Scan

on:  
  push:  
    branches: \[ "main", "develop" \]  
  pull\_request:  
    branches: \[ "main" \]

permissions:  
  contents: read

jobs:  
  secret-scan:  
    name: Gitleaks Secret Scan  
    runs-on: ubuntu-latest  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4  
        with:  
          fetch-depth: 0  
      \- name: Run Gitleaks  
        uses: gitleaks/gitleaks-action@v2  
        env:  
          GITHUB\_TOKEN: \${{ secrets.GITHUB\_TOKEN }}

  sast-scan:  
    name: Semgrep SAST Scan  
    runs-on: ubuntu-latest  
    container:  
      image: semgrep/semgrep  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4  
      \- name: Run Semgrep  
        run: semgrep scan \--config auto \--error

4.  **Commit dan push ke GitHub.** Setelah naik ke repositori, GitHub akan otomatis menjalankan kedua pemindaian ini di tab **Actions**. Flag `--error` di Semgrep memastikan *workflow* gagal (tanda silang merah) kalau ada celah keamanan kritis.  
5.  **Aktifkan Branch Protection (Opsional tapi penting).** Masuk ke **Settings \> Branches \> Add rule** di repositori GitHub kamu, lalu centang **Require status checks to pass before merging** dan pilih `Gitleaks Secret Scan` serta `Semgrep SAST Scan`. Kode yang masih punya celah otomatis nggak akan bisa di-*merge* ke cabang utama.

Pakai *package manager* seperti npm, pip, atau composer, tinggal tambahkan file `.github/dependabot.yml` atau aktifkan **Dependabot alerts** langsung di menu **Settings \> Code security and analysis** di GitHub. 

contoh di bawah ini memakai **stack paling umum**—yaitu **Node.js/TypeScript (`npm`)**, **Python (`pip`)**, dan **GitHub Actions**—yang bisa langsung kamu sesuaikan.

### **1\. Konfigurasi Dependabot (`.github/dependabot.yml`)**

Simpan file ini di `.github/dependabot.yml` agar Dependabot mengecek pembaruan dependensi dan *action* secara rutin (plus *grouping* supaya PR tidak menumpuk):

version: 2  
updates:  
  \# Node.js / TypeScript (npm)  
  \- package-ecosystem: "npm"  
    directory: "/"  
    schedule:  
      interval: "weekly"  
    open-pull-requests-limit: 10  
    groups:  
      dev-dependencies:  
        dependency-type: "development"

  \# Python (pip) \- hapus blok ini jika tidak dipakai  
  \- package-ecosystem: "pip"  
    directory: "/"  
    schedule:  
      interval: "weekly"  
    open-pull-requests-limit: 5

  \# GitHub Actions workflows  
  \- package-ecosystem: "github-actions"  
    directory: "/"  
    schedule:  
      interval: "weekly"

### **2\. Integrasi Snyk di GitHub Actions (`.github/workflows/snyk.yml`)**

Workflow ini menjalankan **Snyk Open Source** (cek kerentanan dependensi) dan **Snyk Code** (SAST pada kode sumber, termasuk hasil *generate* AI).

name: Snyk Security Scan

on:  
  push:  
    branches: \[ "main", "develop" \]  
  pull\_request:  
    branches: \[ "main" \]

permissions:  
  contents: read

jobs:  
  snyk-scan:  
    runs-on: ubuntu-latest  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \# Opsional: siapkan runtime jika proyek butuh build/manifest resolusi  
      \- name: Setup Node.js  
        uses: actions/setup-node@v4  
        with:  
          node-version: "22"  
          cache: "npm"

      \- name: Install dependencies  
        run: npm ci

      \- name: Run Snyk Open Source (SCA)  
        uses: snyk/actions/node@master  
        env:  
          SNYK\_TOKEN: \${{ secrets.SNYK\_TOKEN }}  
        with:  
          args: \--severity-threshold=high

      \- name: Run Snyk Code (SAST)  
        uses: snyk/actions/setup@master  
      \- name: Snyk Code Test  
        env:  
          SNYK\_TOKEN: \${{ secrets.SNYK\_TOKEN }}  
        run: snyk code test \--severity-threshold=high

### **Hal Penting Sebelum Dipakai**

1. **Simpan `SNYK_TOKEN`:** Di GitHub masuk ke **Settings \> Secrets and variables \> Actions \> New repository secret**, lalu tambahkan token dari akun Snyk kamu.  
2. **Sesuaikan *ecosystem* & *directory*:** Untuk *monorepo* atau proyek multi-service (misalnya backend Go/Python dan frontend Next.js), duplikasi blok `updates` dengan `directory` masing-masing (misalnya `/backend`, `/frontend`).  
3. **Ambang batas (`--severity-threshold`):** Mulai dari `high` dulu agar *pipeline* tidak terlalu sering *fail* karena isu minor, lalu naikkan ke `medium` setelah *baseline* bersih.

### **1\. Konfigurasi Dependabot (`.github/dependabot.yml`)**

Simpan di `.github/dependabot.yml` (sesuaikan path `directory` jika struktur foldermu berbeda, misalnya `/api` atau `/apps/laravel`):

version: 2  
updates:  
  \# Backend / Service Go (monorepo)  
  \- package-ecosystem: "gomod"  
    directory: "/services/go-api"  
    schedule:  
      interval: "weekly"  
    open-pull-requests-limit: 10  
    groups:  
      go-minor-patch:  
        update-types:  
          \- "minor"  
          \- "patch"

  \# PHP Laravel (Composer)  
  \- package-ecosystem: "composer"  
    directory: "/apps/laravel"  
    schedule:  
      interval: "weekly"  
    open-pull-requests-limit: 10  
    groups:  
      laravel-dev:  
        dependency-type: "development"

  \# Asset frontend di dalam Laravel (jika pakai npm/Vite)  
  \- package-ecosystem: "npm"  
    directory: "/apps/laravel"  
    schedule:  
      interval: "weekly"  
    open-pull-requests-limit: 5

  \# GitHub Actions workflows di root repo  
  \- package-ecosystem: "github-actions"  
    directory: "/"  
    schedule:  
      interval: "weekly"

### **2\. Workflow Snyk di GitHub Actions (`.github/workflows/snyk-monorepo.yml`)**

Menjalankan **Snyk Open Source (SCA)** secara terpisah per *service* (`go-api` dan `laravel`) dengan `fail-fast: false` agar satu *service* gagal tidak menutupi hasil *service* lain, lalu **Snyk Code (SAST)** untuk seluruh monorepo.

name: Snyk Security Scan (Monorepo)

on:

  push:

    branches: \[ "main", "develop" \]

  pull\_request:

    branches: \[ "main" \]

permissions:

  contents: read

jobs:

  snyk-go:

    name: Snyk Go (SCA)

    runs-on: ubuntu-latest

    defaults:

      run:

        working-directory: services/go-api

    steps:

      \- name: Checkout code

        uses: actions/checkout@v4

      \- name: Setup Go

        uses: actions/setup-go@v5

        with:

          go-version: "1.23"

          cache-dependency-path: services/go-api/go.sum

      \- name: Run Snyk Open Source (Go)

        uses: snyk/actions/golang@master

        env:

          SNYK\_TOKEN: \${{ secrets.SNYK\_TOKEN }}

        with:

          args: \--severity-threshold=high

  snyk-laravel:

    name: Snyk Laravel (Composer SCA)

    runs-on: ubuntu-latest

    defaults:

      run:

        working-directory: apps/laravel

    steps:

      \- name: Checkout code

        uses: actions/checkout@v4

      \- name: Setup PHP & Composer

        uses: shivammathur/setup-php@v2

        with:

          php-version: "8.3"

          tools: composer

          coverage: none

      \- name: Install dependencies (no dev)

        run: composer install \--no-interaction \--prefer-dist \--no-progress \--no-dev

      \- name: Run Snyk Open Source (Composer)

        uses: snyk/actions/composer@master

        env:

          SNYK\_TOKEN: \${{ secrets.SNYK\_TOKEN }}

        with:

          args: \--severity-threshold=high

  snyk-code:

    name: Snyk Code (SAST)

    runs-on: ubuntu-latest

    steps:

      \- name: Checkout code

        uses: actions/checkout@v4

      \- name: Install Snyk CLI

        uses: snyk/actions/setup@master

      \- name: Run Snyk Code Test

        env:

          SNYK\_TOKEN: \${{ secrets.SNYK\_TOKEN }}

        run: snyk code test \--severity-threshold=high

### **Catatan Penyesuaian Monorepo**

* **Path filter (opsional, hemat *minutes* CI):** Tambahkan `paths:` pada `on.push` dan `on.pull_request` per *job* (atau pakai `dorny/paths-filter`) bila monorepo sudah besar sehingga perubahan di `apps/laravel` tidak memicu ulang scan `services/go-api`.  
* **Laravel tanpa *vendor* di repo:** Pastikan `composer install` berjalan sebelum Snyk Composer agar resolusi dependensi akurat; jika ada paket privat, siapkan kredensial Composer di *secret* CI.  
* **Go multi-module:** Jika ada beberapa `go.mod`, duplikasi *job* `snyk-go` atau gunakan `strategy.matrix` dengan daftar direktori modul.

Berikut pembaruan **GitHub Actions workflow** untuk monorepo dengan **path filter** (memakai `dorny/paths-filter` agar *scan* hanya berjalan pada *service* yang berubah) serta contoh **aturan kustom Semgrep** untuk **Go** dan **PHP Laravel**.

### **1\. GitHub Actions dengan Path Filter (`.github/workflows/snyk-monorepo.yml`)**

name: Snyk Security Scan (Monorepo)

on:

  push:

    branches: \[ "main", "develop" \]

  pull\_request:

    branches: \[ "main" \]

permissions:

  contents: read

jobs:

  changes:

    name: Detect Changed Paths

    runs-on: ubuntu-latest

    outputs:

      go: \${{ steps.filter.outputs.go }}

      laravel: \${{ steps.filter.outputs.laravel }}

      workflow: \${{ steps.filter.outputs.workflow }}

    steps:

      \- name: Checkout code

        uses: actions/checkout@v4

      \- name: Path filter

        uses: dorny/paths-filter@v3

        id: filter

        with:

          filters: \|

            go:

              \- 'services/go-api/\*\*'

            laravel:

              \- 'apps/laravel/\*\*'

            workflow:

              \- '.github/workflows/\*\*'

              \- '.semgrep/\*\*'

  snyk-go:

    name: Snyk Go (SCA)

    needs: changes

    if: \${{ needs.changes.outputs.go \== 'true' \|\| needs.changes.outputs.workflow \== 'true' }}

    runs-on: ubuntu-latest

    defaults:

      run:

        working-directory: services/go-api

    steps:

      \- name: Checkout code

        uses: actions/checkout@v4

      \- name: Setup Go

        uses: actions/setup-go@v5

        with:

          go-version: "1.23"

          cache-dependency-path: services/go-api/go.sum

      \- name: Run Snyk Open Source (Go)

        uses: snyk/actions/golang@master

        env:

          SNYK\_TOKEN: \${{ secrets.SNYK\_TOKEN }}

        with:

          args: \--severity-threshold=high

  snyk-laravel:

    name: Snyk Laravel (Composer SCA)

    needs: changes

    if: \${{ needs.changes.outputs.laravel \== 'true' \|\| needs.changes.outputs.workflow \== 'true' }}

    runs-on: ubuntu-latest

    defaults:

      run:

        working-directory: apps/laravel

    steps:

      \- name: Checkout code

        uses: actions/checkout@v4

      \- name: Setup PHP & Composer

        uses: shivammathur/setup-php@v2

        with:

          php-version: "8.3"

          tools: composer

          coverage: none

      \- name: Install dependencies (no dev)

        run: composer install \--no-interaction \--prefer-dist \--no-progress \--no-dev

      \- name: Run Snyk Open Source (Composer)

        uses: snyk/actions/composer@master

        env:

          SNYK\_TOKEN: \${{ secrets.SNYK\_TOKEN }}

        with:

          args: \--severity-threshold=high

  snyk-code:

    name: Snyk Code (SAST)

    needs: changes

    if: \${{ needs.changes.outputs.go \== 'true' \|\| needs.changes.outputs.laravel \== 'true' \|\| needs.changes.outputs.workflow \== 'true' }}

    runs-on: ubuntu-latest

    steps:

      \- name: Checkout code

        uses: actions/checkout@v4

      \- name: Install Snyk CLI

        uses: snyk/actions/setup@master

      \- name: Run Snyk Code Test

        env:

          SNYK\_TOKEN: \${{ secrets.SNYK\_TOKEN }}

        run: snyk code test \--severity-threshold=high

### **2\. Contoh Aturan Semgrep untuk Go (`.semgrep/go-security.yml`)**

Menangkap pola yang sering lolos dari kode hasil AI: **TLS certificate verification dimatikan** (`InsecureSkipVerify: true`) dan **SQL string concatenation** pada `db.Query`/`db.Exec`.

rules:  
  \- id: go-insecure-skip-verify  
    languages: \[go\]  
    severity: ERROR  
    message: "TLS InsecureSkipVerify diaktifkan; rentan MITM attack pada kode hasil AI."  
    pattern: \|  
      \&tls.Config{..., InsecureSkipVerify: true, ...}

  \- id: go-sql-string-concat  
    languages: \[go\]  
    severity: ERROR  
    message: "Hindari konkatenasi string pada query SQL; gunakan parameterized query."  
    patterns:  
      \- pattern-either:  
          \- pattern: \$DB.Query("..." \+ \$VAR, ...)  
          \- pattern: \$DB.Exec("..." \+ \$VAR, ...)  
          \- pattern: \$DB.Query(fmt.Sprintf("...", \$VAR), ...)  
          \- pattern: \$DB.Exec(fmt.Sprintf("...", \$VAR), ...)

### **3\. Contoh Aturan Semgrep untuk PHP Laravel (`.semgrep/laravel-security.yml`)**

Menangkap pola rawan di Laravel: **raw SQL dengan variabel langsung** (`DB::raw($var)`) dan **render HTML mentah di Blade** (`{!! $var !!}` tanpa fungsi sanitasi/purifier).

rules:  
  \- id: laravel-db-raw-var  
    languages: \[php\]  
    severity: ERROR  
    message: "DB::raw menerima variabel langsung; gunakan bindings agar aman dari SQL injection."  
    patterns:  
      \- pattern: DB::raw(\$VAR)  
      \- pattern-not: DB::raw("...")

  \- id: laravel-blade-unescaped-output  
    languages: \[regex\]  
    paths:  
      include:  
        \- "\*.blade.php"  
    severity: WARNING  
    message: "Output Blade unescaped ({\!\! ... \!\!}) terdeteksi; pastikan sudah disanitasi sebelum di-render."  
    pattern: '\\{\\\!\\\!\\s\*\\\$\[a-zA-Z0-9\_\>-\]+\\s\*\\\!\\\!\\}'

### **Cara Menjalankan Lokal & di CI**

* **Tes aturan lokal:** `semgrep scan --config .semgrep --error`  
* **Catatan branch protection:** Karena *job* `snyk-go` dan `snyk-laravel` bisa berstatus *skipped* saat tidak ada perubahan di foldernya, pastikan *required check* di GitHub memilih *job* yang konsisten atau tambahkan *aggregator job* kecil (`all-checks`) jika butuh *status check* yang selalu muncul.

Berikut **job aggregator** untuk *branch protection* di GitHub Actions (agar *status check* selalu konsisten meski ada *job* yang di-*skip* oleh path filter) serta **aturan Semgrep** untuk mendeteksi *hardcoded secret* dan *JWT* (termasuk pola yang sering muncul di kode hasil AI).

### **1\. Job Aggregator di GitHub Actions**

Tambahkan *job* `security-gate` di bagian akhir `.github/workflows/snyk-monorepo.yml` dengan `if: always()`. GitHub Actions akan mengevaluasi hasil tiap *job* di `needs`:

* **`success` atau `skipped`** → dianggap lolos (aman untuk path filter).  
* **`failure`, `cancelled`, atau `timed_out`** → `security-gate` gagal (`exit 1`) dan memblokir *merge*.

security-gate:  
    name: Security Gate (Branch Protection)  
    runs-on: ubuntu-latest  
    if: always()  
    needs:  
      \- changes  
      \- snyk-go  
      \- snyk-laravel  
      \- snyk-code  
    steps:  
      \- name: Evaluate security checks  
        shell: bash  
        env:  
          CHANGES\_RESULT: \${{ needs.changes.result }}  
          GO\_RESULT: \${{ needs.snyk-go.result }}  
          LARAVEL\_RESULT: \${{ needs.snyk-laravel.result }}  
          CODE\_RESULT: \${{ needs.snyk-code.result }}  
        run: \|  
          set \-euo pipefail  
          echo "changes=\${CHANGES\_RESULT}"  
          echo "snyk-go=\${GO\_RESULT}"  
          echo "snyk-laravel=\${LARAVEL\_RESULT}"  
          echo "snyk-code=\${CODE\_RESULT}"

          for status in "$CHANGE{S}_{R}ESULT""${GO\_RESULT}" "$LARAVE{L}_{R}ESULT""${CODE\_RESULT}"; do  
            case "\${status}" in  
              success\|skipped) ;;  
              \*)  
                echo "::error::Security check failed with status: \${status}"  
                exit 1  
                ;;  
            esac  
          done

Di **Branch Protection / Ruleset** GitHub, cukup jadikan **`Security Gate (Branch Protection)`** sebagai satu-satunya *required status check*—tidak perlu mendaftarkan *job* per-service yang bisa berstatus *skipped*. 

### **2\. Aturan Semgrep: Hardcoded Secret & JWT (`.semgrep/secrets-jwt.yml`)**

Aturan ini menargetkan *secret* statis (API key/token/password literal) serta token JWT yang di-*hardcode* atau di-*decode* tanpa verifikasi *signature* di kode Go, PHP, JS/TS, dan Python.

rules:  
  \- id: hardcoded-api-key-or-token  
    languages: \[generic\]  
    severity: ERROR  
    message: "Terdeteksi kemungkinan hardcoded API key/token/secret. Pindahkan ke environment variable atau secret manager."  
    paths:  
      exclude:  
        \- "\*.test.\*"  
        \- "\*\_test.go"  
        \- "\*.spec.\*"  
        \- "\*.example"  
        \- ".env\*"  
    patterns:  
      \- pattern-regex: '(?i)(api\[\_-\]?key\|secret\[\_-\]?key\|access\[\_-\]?token\|auth\[\_-\]?token\|client\[\_-\]?secret\|private\[\_-\]?key)\\s\*\[:=\]\\s\*\["\\x27\]\[A-Za-z0-9\_\\-\\.\\/+=\]{16,}\["\\x27\]'  
      \- pattern-not-regex: '(?i)(changeme\|example\|dummy\|placeholder\|your\[\_-\]?api\[\_-\]?key\|test\[\_-\]?key\|xxxx)'

  \- id: hardcoded-jwt-token  
    languages: \[generic\]  
    severity: ERROR  
    message: "Terdeteksi JWT token di-hardcode di dalam kode. Hindari menyematkan token statis (bisa bocor di repo & git history)."  
    paths:  
      exclude:  
        \- "\*.example"  
        \- "fixtures/\*\*"  
    pattern-regex: '\\beyJ\[A-Za-z0-9\_-\]{8,}\\.\[A-Za-z0-9\_-\]{8,}\\.\[A-Za-z0-9\_-\]{8,}\\b'

  \- id: jwt-decode-without-verification-go  
    languages: \[go\]  
    severity: ERROR  
    message: "ParseUnverified pada JWT melewati validasi signature. Gunakan ParseWithClaims dengan verifikasi signing key."  
    pattern: (jwt.NewParser()).ParseUnverified(...)

  \- id: jwt-weak-hardcoded-hmac-secret  
    languages: \[generic\]  
    severity: WARNING  
    message: "Kunci HMAC/JWT terdeteksi menggunakan literal pendek atau umum. Gunakan secret acak berentropi tinggi dari env."  
    patterns:  
      \- pattern-regex: '(?i)(jwt\[\_-\]?secret\|signing\[\_-\]?key\|hmac\[\_-\]?secret)\\s\*\[:=\]\\s\*\["\\x27\](secret\|supersecret\|jwtsecret\|changeme\|123456\|dev-secret)\["\\x27\]'

### **Tips Operasional**

* **Kurangi *false positive*:** Tambahkan direktori *mock/seed* ke `paths.exclude` bila *test fixture* memakai format mirip token.  
* **Lapisan tambahan:** Tetap pertahankan *secret scanning* di tingkat repositori (GitHub Secret Scanning / Gitleaks) karena Semgrep tidak memindai riwayat *commit* lama secara penuh seperti *scanner* git history.

Berikut **GitHub Ruleset (JSON)** untuk mewajibkan *status check* `Security Gate (Branch Protection)` pada *branch* utama, serta struktur **unit test Semgrep** (`semgrep --test`) untuk memverifikasi aturan `.semgrep/secrets-jwt.yml` (dan aturan Go/Laravel yang sudah dibuat sebelumnya).

### **1\. GitHub Ruleset (JSON)**

Simpan sebagai `ruleset-main-security-gate.json` (atau impor langsung lewat **Settings \> Rules \> Rulesets \> New branch ruleset \> Import** di GitHub):

{  
  "name": "Protect main with Security Gate",  
  "target": "branch",  
  "enforcement": "active",  
  "conditions": {  
    "ref\_name": {  
      "include": \[  
        "refs/heads/main"  
      \],  
      "exclude": \[\]  
    }  
  },  
  "rules": \[  
    {  
      "type": "deletion"  
    },  
    {  
      "type": "non\_fast\_forward"  
    },  
    {  
      "type": "pull\_request",  
      "parameters": {  
        "required\_approving\_review\_count": 1,  
        "dismiss\_stale\_reviews\_on\_push": true,  
        "require\_code\_owner\_review": true,  
        "require\_last\_push\_approval": false,  
        "required\_review\_thread\_resolution": true  
      }  
    },  
    {  
      "type": "required\_status\_checks",  
      "parameters": {  
        "strict\_required\_status\_checks\_policy": true,  
        "do\_not\_enforce\_on\_create": false,  
        "required\_status\_checks": \[  
          {  
            "context": "Security Gate (Branch Protection)"  
          }  
        \]  
      }  
    }  
  \]  
}

> Catatan: `strict_required_status_checks_policy: true` mewajibkan *branch* PR up-to-date terhadap `main` sebelum di-*merge*, dan `context` harus sama persis dengan nama *job aggregator* (`Security Gate (Branch Protection)`).

### **2\. Unit Test Semgrep (`semgrep --test`)**

Agar `semgrep --test` mengenali file uji, **nama file sampel harus sama dengan nama file rule** (tanpa ekstensi `.yml` tambahan, misalnya `secrets-jwt.yml` → `secrets-jwt.go` / `secrets-jwt.py` / `secrets-jwt.php` sesuai bahasa atau konvensi direktori tes).

Struktur direktori yang disarankan:

.semgrep/  
├── secrets-jwt.yml  
└── tests/  
    └── secrets-jwt/  
        ├── sample.go  
        └── sample.py

#### **Contoh File Uji: `.semgrep/tests/secrets-jwt/sample.go`**

Gunakan komentar `// ruleid: <rule-id>` untuk kasus positif (wajib terdeteksi) dan `// ok: <rule-id>` untuk kasus negatif (tidak boleh *false positive*):

package samples

import "github.com/golang-jwt/jwt/v5"

// ruleid: hardcoded-api-key-or-token  
const apiKey \= "AKIAIOSFODNN7EXAMPLE12345"

// ok: hardcoded-api-key-or-token  
const exampleApiKey \= "your\_api\_key\_placeholder"

// ruleid: hardcoded-jwt-token  
const leakedJWT \= "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N\_XgL0n3I9PlFUP0THsR8U"

// ruleid: jwt-weak-hardcoded-hmac-secret  
const jwtSecret \= "supersecret"

func parseDemo(tokenStr string) {  
	// ruleid: jwt-decode-without-verification-go  
	\_, \_, \_ \= new(jwt.Parser).ParseUnverified(tokenStr, jwt.MapClaims{})  
}

Contoh File Uji: `.semgrep/tests/secrets-jwt/sample.py` 

\# ruleid: hardcoded-api-key-or-token  
AUTH\_TOKEN \= "ghp\_1234567890abcdef1234567890abcdef1234"

\# ok: hardcoded-api-key-or-token  
DUMMY\_TOKEN \= "changeme"

\# ruleid: hardcoded-jwt-token  
BEARER \= "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoiYWRtaW4ifQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV\_adQssw5c"

Menjalankan Unit Test (Lokal & CI) 

semgrep \--test \--config .semgrep/secrets-jwt.yml .semgrep/tests/secrets-jwt

Untuk memasukkannya ke GitHub Actions, tambahkan *step* pengujian *rule* sebelum *scan* penuh agar perubahan *rule* di `.semgrep/` tidak merusak deteksi yang sudah ada. 

Berikut **job `semgrep-rule-test`** untuk GitHub Actions serta **unit test Semgrep** (`semgrep --test`) untuk aturan **Go** (`.semgrep/go-security.yml`) dan **PHP Laravel** (`.semgrep/laravel-security.yml`).

### **1\. Job `semgrep-rule-test` di GitHub Actions**

Tambahkan job ini ke `.github/workflows/snyk-monorepo.yml` (dan sertakan `semgrep-rule-test` ke dalam `needs` serta pengecekan hasil di `security-gate` agar *branch protection* ikut memblokir PR jika *rule* Semgrep gagal tes):

semgrep-rule-test:  
    name: Semgrep Rule Tests  
    runs-on: ubuntu-latest  
    container:  
      image: returntocorp/semgrep:latest  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Test Go security rules  
        run: semgrep \--test \--config .semgrep/go-security.yml .semgrep/tests/go-security

      \- name: Test Laravel security rules  
        run: semgrep \--test \--config .semgrep/laravel-security.yml .semgrep/tests/laravel-security

      \- name: Test secrets & JWT rules  
        run: semgrep \--test \--config .semgrep/secrets-jwt.yml .semgrep/tests/secrets-jwt

Jangan lupa perbarui `security-gate`:

* Tambahkan `- semgrep-rule-test` di `needs:`.  
* Tambahkan `RULE_TEST_RESULT: ${{ needs.semgrep-rule-test.result }}` di `env:`.  
* Masukkan `"${RULE_TEST_RESULT}"` ke loop `for status in ...`.

### **2\. Struktur Folder Unit Test**

.semgrep/  
├── go-security.yml  
├── laravel-security.yml  
├── secrets-jwt.yml  
└── tests/  
    ├── go-security/  
    │   └── sample.go  
    └── laravel-security/  
        └── sample.php

3\. Unit Test Semgrep untuk Go (`.semgrep/tests/go-security/sample.go`)   
package samples

import (  
	"crypto/tls"  
	"database/sql"  
	"fmt"  
)

func tlsSamples() \*tls.Config {  
	// ruleid: go-insecure-skip-verify  
	return \&tls.Config{InsecureSkipVerify: true}  
}

func sqlSamples(db \*sql.DB, userID string) {  
	// ruleid: go-sql-string-concat  
	\_, \_ \= db.Query("SELECT \* FROM users WHERE id \= " \+ userID)

	// ruleid: go-sql-string-concat  
	\_, \_ \= db.Exec(fmt.Sprintf("DELETE FROM sessions WHERE id \= %s", userID))

	// ok: go-sql-string-concat  
	\_, \_ \= db.Query("SELECT \* FROM users WHERE id \= \$1", userID)  
}

4\. Unit Test Semgrep untuk PHP Laravel (`.semgrep/tests/laravel-security/sample.php`) 

\<?php

use Illuminate\\Support\\Facades\\DB;

function laravelSamples(string \$column, string \$rawHtml)  
{  
    // ruleid: laravel-db-raw-var  
    $expr=DB::raw($column);

    // ok: laravel-db-raw-var  
    \$safeExpr \= DB::raw("COUNT(\*) as total");

    // ruleid: laravel-blade-unescaped-output  
    echo "{\!\! \$rawHtml \!\!}";

    // ok: laravel-blade-unescaped-output  
    echo "{{ \$rawHtml }}";

    return \[\$expr, \$safeExpr\];  
}

Verifikasi Lokal 

semgrep \--test \--config .semgrep/go-security.yml .semgrep/tests/go-security  
semgrep \--test \--config .semgrep/laravel-security.yml .semgrep/tests/laravel-security

Berikut pembaruan lengkap untuk `.github/workflows/snyk-monorepo.yml` yang menambahkan:

1. **Path filter khusus `semgrep`** (di job `changes`) agar `semgrep-rule-test` hanya berjalan saat ada perubahan pada `.semgrep/**` atau workflow.  
2. **Job `semgrep-scan` (scan Semgrep penuh)** yang berjalan setelah `semgrep-rule-test` lolos dan memindai kode monorepo (`services/go-api`, `apps/laravel`, serta aturan kustom `.semgrep`).  
3. **Update `security-gate`** agar ikut mengevaluasi hasil `semgrep-rule-test` dan `semgrep-scan`.

### **1\. Workflow Monorepo Lengkap (`.github/workflows/snyk-monorepo.yml`)**

name: Snyk & Semgrep Security Scan (Monorepo)

on:  
  push:  
    branches: \[ "main", "develop" \]  
  pull\_request:  
    branches: \[ "main" \]

permissions:  
  contents: read

jobs:  
  changes:  
    name: Detect Changed Paths  
    runs-on: ubuntu-latest  
    outputs:  
      go: \${{ steps.filter.outputs.go }}  
      laravel: \${{ steps.filter.outputs.laravel }}  
      semgrep: \${{ steps.filter.outputs.semgrep }}  
      workflow: \${{ steps.filter.outputs.workflow }}  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Path filter  
        uses: dorny/paths-filter@v3  
        id: filter  
        with:  
          filters: \|  
            go:  
              \- 'services/go-api/\*\*'  
            laravel:  
              \- 'apps/laravel/\*\*'  
            semgrep:  
              \- '.semgrep/\*\*'  
            workflow:  
              \- '.github/workflows/\*\*'

  semgrep-rule-test:  
    name: Semgrep Rule Tests  
    needs: changes  
    if: \${{ needs.changes.outputs.semgrep \== 'true' \|\| needs.changes.outputs.workflow \== 'true' }}  
    runs-on: ubuntu-latest  
    container:  
      image: semgrep/semgrep  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Test Go security rules  
        run: semgrep \--test \--config .semgrep/go-security.yml .semgrep/tests/go-security

      \- name: Test Laravel security rules  
        run: semgrep \--test \--config .semgrep/laravel-security.yml .semgrep/tests/laravel-security

      \- name: Test secrets & JWT rules  
        run: semgrep \--test \--config .semgrep/secrets-jwt.yml .semgrep/tests/secrets-jwt

  semgrep-scan:  
    name: Semgrep Full Scan  
    needs:  
      \- changes  
      \- semgrep-rule-test  
    if: \>-  
      always() &&  
      (needs.semgrep-rule-test.result \== 'success' \|\| needs.semgrep-rule-test.result \== 'skipped') &&  
      (needs.changes.outputs.go \== 'true' \|\| needs.changes.outputs.laravel \== 'true' \|\| needs.changes.outputs.semgrep \== 'true' \|\| needs.changes.outputs.workflow \== 'true')  
    runs-on: ubuntu-latest  
    container:  
      image: semgrep/semgrep  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Run Semgrep custom rules & auto config  
        run: \|  
          semgrep scan \\  
            \--config .semgrep/go-security.yml \\  
            \--config .semgrep/laravel-security.yml \\  
            \--config .semgrep/secrets-jwt.yml \\  
            \--config p/default \\  
            \--error \\  
            services/go-api apps/laravel

  snyk-go:  
    name: Snyk Go (SCA)  
    needs: changes  
    if: \${{ needs.changes.outputs.go \== 'true' \|\| needs.changes.outputs.workflow \== 'true' }}  
    runs-on: ubuntu-latest  
    defaults:  
      run:  
        working-directory: services/go-api  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Setup Go  
        uses: actions/setup-go@v5  
        with:  
          go-version: "1.23"  
          cache-dependency-path: services/go-api/go.sum

      \- name: Run Snyk Open Source (Go)  
        uses: snyk/actions/golang@master  
        env:  
          SNYK\_TOKEN: \${{ secrets.SNYK\_TOKEN }}  
        with:  
          args: \--severity-threshold=high

  snyk-laravel:  
    name: Snyk Laravel (Composer SCA)  
    needs: changes  
    if: \${{ needs.changes.outputs.laravel \== 'true' \|\| needs.changes.outputs.workflow \== 'true' }}  
    runs-on: ubuntu-latest  
    defaults:  
      run:  
        working-directory: apps/laravel  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Setup PHP & Composer  
        uses: shivammathur/setup-php@v2  
        with:  
          php-version: "8.3"  
          tools: composer  
          coverage: none

      \- name: Install dependencies (no dev)  
        run: composer install \--no-interaction \--prefer-dist \--no-progress \--no-dev

      \- name: Run Snyk Open Source (Composer)  
        uses: snyk/actions/composer@master  
        env:  
          SNYK\_TOKEN: \${{ secrets.SNYK\_TOKEN }}  
        with:  
          args: \--severity-threshold=high

  snyk-code:  
    name: Snyk Code (SAST)  
    needs: changes  
    if: \${{ needs.changes.outputs.go \== 'true' \|\| needs.changes.outputs.laravel \== 'true' \|\| needs.changes.outputs.workflow \== 'true' }}  
    runs-on: ubuntu-latest  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Install Snyk CLI  
        uses: snyk/actions/setup@master

      \- name: Run Snyk Code Test  
        env:  
          SNYK\_TOKEN: \${{ secrets.SNYK\_TOKEN }}  
        run: snyk code test \--severity-threshold=high

  security-gate:  
    name: Security Gate (Branch Protection)  
    runs-on: ubuntu-latest  
    if: always()  
    needs:  
      \- changes  
      \- semgrep-rule-test  
      \- semgrep-scan  
      \- snyk-go  
      \- snyk-laravel  
      \- snyk-code  
    steps:  
      \- name: Evaluate security checks  
        shell: bash  
        env:  
          CHANGES\_RESULT: \${{ needs.changes.result }}  
          RULE\_TEST\_RESULT: \${{ needs.semgrep-rule-test.result }}  
          SEMGREP\_SCAN\_RESULT: \${{ needs.semgrep-scan.result }}  
          GO\_RESULT: \${{ needs.snyk-go.result }}  
          LARAVEL\_RESULT: \${{ needs.snyk-laravel.result }}  
          CODE\_RESULT: \${{ needs.snyk-code.result }}  
        run: \|  
          set \-euo pipefail  
          echo "changes=\${CHANGES\_RESULT}"  
          echo "semgrep-rule-test=\${RULE\_TEST\_RESULT}"  
          echo "semgrep-scan=\${SEMGREP\_SCAN\_RESULT}"  
          echo "snyk-go=\${GO\_RESULT}"  
          echo "snyk-laravel=\${LARAVEL\_RESULT}"  
          echo "snyk-code=\${CODE\_RESULT}"

          for status in \\  
            "\${CHANGES\_RESULT}" \\  
            "\${RULE\_TEST\_RESULT}" \\  
            "\${SEMGREP\_SCAN\_RESULT}" \\  
            "\${GO\_RESULT}" \\  
            "\${LARAVEL\_RESULT}" \\  
            "\${CODE\_RESULT}"  
          do  
            case "\${status}" in  
              success\|skipped) ;;  
              \*)  
                echo "::error::Security check failed with status: \${status}"  
                exit 1  
                ;;  
            esac  
          done

### **Catatan Singkat**

* **Urutan gate:** Jika PR hanya mengubah `.semgrep/**`, `semgrep-rule-test` wajib lolos dulu sebelum `semgrep-scan` berjalan; jika `semgrep-rule-test` gagal, `semgrep-scan` di-`skip` dan `security-gate` otomatis memblokir *merge*.  
* **Performa `p/default`:** Jika waktu *scan* terasa panjang di repo besar, kamu bisa mengganti `--config p/default` menjadi `--config p/golang` dan `--config p/php` atau memisahkannya per *job* berbasis *path filter*.

Kedua lanjutan untuk merapikan dokumentasi di `.github/workflows/snyk-monorepo.yml` (dan sekalian cocok untuk disalin ke dokumenmu):

### **1\. SARIF Upload ke GitHub Code Scanning (Security Tab)**

Tambahkan `permissions` keamanan (`security-events: write`) di level *job* `semgrep-scan`, simpan hasil scan ke format SARIF, lalu unggah ke tab **Security \> Code scanning alerts** di GitHub:

semgrep-scan:  
    name: Semgrep Full Scan  
    needs:  
      \- changes  
      \- semgrep-rule-test  
    permissions:  
      contents: read  
      security-events: write  
    if: \>-  
      always() &&  
      (needs.semgrep-rule-test.result \== 'success' \|\| needs.semgrep-rule-test.result \== 'skipped') &&  
      (needs.changes.outputs.go \== 'true' \|\| needs.changes.outputs.laravel \== 'true' \|\| needs.changes.outputs.semgrep \== 'true' \|\| needs.changes.outputs.workflow \== 'true')  
    runs-on: ubuntu-latest  
    container:  
      image: semgrep/semgrep  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Run Semgrep (SARIF output)  
        run: \|  
          semgrep scan \\  
            \--config .semgrep/go-security.yml \\  
            \--config .semgrep/laravel-security.yml \\  
            \--config .semgrep/secrets-jwt.yml \\  
            \--config p/default \\  
            \--sarif \\  
            \--output semgrep.sarif \\  
            \--error \\  
            services/go-api apps/laravel

      \- name: Upload SARIF to GitHub Security  
        if: always()  
        uses: github/codeql-action/upload-sarif@v3  
        with:  
          sarif\_file: semgrep.sarif  
          category: semgrep-monorepo

> Catatan: `if: always()` pada langkah *upload* SARIF memastikan temuan tetap tercatat di tab Security meskipun `--error` membuat *step* scan gagal.

### **2\. Pisahkan `semgrep-scan` per Service (Go & Laravel)**

Ganti satu *job* `semgrep-scan` menjadi dua *job* terpisah dengan *path filter* masing-masing supaya log *review* lebih rapi dan hemat waktu CI:

semgrep-go:  
    name: Semgrep Go Scan  
    needs:  
      \- changes  
      \- semgrep-rule-test  
    if: \>-  
      always() &&  
      (needs.semgrep-rule-test.result \== 'success' \|\| needs.semgrep-rule-test.result \== 'skipped') &&  
      (needs.changes.outputs.go \== 'true' \|\| needs.changes.outputs.semgrep \== 'true' \|\| needs.changes.outputs.workflow \== 'true')  
    runs-on: ubuntu-latest  
    container:  
      image: semgrep/semgrep  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Run Semgrep Go  
        run: \|  
          semgrep scan \\  
            \--config .semgrep/go-security.yml \\  
            \--config .semgrep/secrets-jwt.yml \\  
            \--config p/golang \\  
            \--error \\  
            services/go-api

  semgrep-laravel:  
    name: Semgrep Laravel Scan  
    needs:  
      \- changes  
      \- semgrep-rule-test  
    if: \>-  
      always() &&  
      (needs.semgrep-rule-test.result \== 'success' \|\| needs.semgrep-rule-test.result \== 'skipped') &&  
      (needs.changes.outputs.laravel \== 'true' \|\| needs.changes.outputs.semgrep \== 'true' \|\| needs.changes.outputs.workflow \== 'true')  
    runs-on: ubuntu-latest  
    container:  
      image: semgrep/semgrep  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Run Semgrep Laravel  
        run: \|  
          semgrep scan \\  
            \--config .semgrep/laravel-security.yml \\  
            \--config .semgrep/secrets-jwt.yml \\  
            \--config p/php \\  
            \--error \\  
            apps/laravel

Jangan lupa sesuaikan `security-gate` agar `needs` dan pengecekan statusnya memakai `semgrep-go` serta `semgrep-laravel` (bukan `semgrep-scan`). 

Ini ringkasan **daftar isi**, **struktur folder** (termasuk penyesuaian typo "polder" → **folder**), serta blok **`security-gate` versi final** yang sudah disesuaikan dengan `semgrep-go`, `semgrep-laravel`, `semgrep-rule-test`, `snyk-go`, `snyk-laravel`, dan `snyk-code`.

### **1\. Ringkasan Daftar Isi Dokumentasi DevSecOps (Monorepo Go & Laravel)**

1. **Pendahuluan & Risiko Keamanan Kode AI**  
2. **Manajemen Dependensi (`Dependabot`)** — `.github/dependabot.yml`  
3. **Pemindaian Dependensi & SAST (`Snyk`)** — `snyk-go`, `snyk-laravel`, `snyk-code`  
4. **Path Filter & Optimasi CI** — `dorny/paths-filter`  
5. **Aturan Kustom `Semgrep`** — Go, PHP Laravel, dan Secrets/JWT  
6. **Unit Test Aturan `Semgrep`** — `semgrep --test` (positif & negatif)  
7. **Workflow GitHub Actions Monorepo** — `semgrep-rule-test`, `semgrep-go`, `semgrep-laravel`, SARIF upload  
8. **Branch Protection & Aggregator Gate** — GitHub Ruleset JSON & `security-gate`  
9. **Checklist Operasional & Troubleshooting**

### **2\. Struktur Folder Final**

repo-root/  
├── .github/  
│   ├── dependabot.yml  
│   └── workflows/  
│       ├── security-scan.yml              \# Opsional: Gitleaks \+ Semgrep dasar  
│       └── snyk-monorepo.yml              \# Workflow utama monorepo \+ SARIF \+ gate  
├── .semgrep/  
│   ├── go-security.yml  
│   ├── laravel-security.yml  
│   ├── secrets-jwt.yml  
│   └── tests/  
│       ├── go-security/  
│       │   └── sample.go  
│       ├── laravel-security/  
│       │   └── sample.php  
│       └── secrets-jwt/  
│           ├── sample.go  
│           └── sample.py  
├── apps/  
│   └── laravel/                           \# Aplikasi PHP Laravel (Composer \+ Vite/npm)  
├── services/  
│   └── go-api/                            \# Layanan Go (go.mod / go.sum)  
└── ruleset-main-security-gate.json        \# Template impor GitHub Ruleset

### **3\. Blok `security-gate` Versi Final**

Gunakan blok ini di `.github/workflows/snyk-monorepo.yml` agar mencakup seluruh *job* aktif (`semgrep-rule-test`, `semgrep-go`, `semgrep-laravel`, `snyk-go`, `snyk-laravel`, `snyk-code`) dan tetap aman terhadap status `skipped` akibat *path filter*:

security-gate:  
    name: Security Gate (Branch Protection)  
    runs-on: ubuntu-latest  
    if: always()  
    needs:  
      \- changes  
      \- semgrep-rule-test  
      \- semgrep-go  
      \- semgrep-laravel  
      \- snyk-go  
      \- snyk-laravel  
      \- snyk-code  
    steps:  
      \- name: Evaluate security checks  
        shell: bash  
        env:  
          CHANGES\_RESULT: \${{ needs.changes.result }}  
          RULE\_TEST\_RESULT: \${{ needs.semgrep-rule-test.result }}  
          SEMGREP\_GO\_RESULT: \${{ needs.semgrep-go.result }}  
          SEMGREP\_LARAVEL\_RESULT: \${{ needs.semgrep-laravel.result }}  
          SNYK\_GO\_RESULT: \${{ needs.snyk-go.result }}  
          SNYK\_LARAVEL\_RESULT: \${{ needs.snyk-laravel.result }}  
          SNYK\_CODE\_RESULT: \${{ needs.snyk-code.result }}  
        run: \|  
          set \-euo pipefail  
          echo "changes=\${CHANGES\_RESULT}"  
          echo "semgrep-rule-test=\${RULE\_TEST\_RESULT}"  
          echo "semgrep-go=\${SEMGREP\_GO\_RESULT}"  
          echo "semgrep-laravel=\${SEMGREP\_LARAVEL\_RESULT}"  
          echo "snyk-go=\${SNYK\_GO\_RESULT}"  
          echo "snyk-laravel=\${SNYK\_LARAVEL\_RESULT}"  
          echo "snyk-code=\${SNYK\_CODE\_RESULT}"

          for status in \\  
            "\${CHANGES\_RESULT}" \\  
            "\${RULE\_TEST\_RESULT}" \\  
            "\${SEMGREP\_GO\_RESULT}" \\  
            "\${SEMGREP\_LARAVEL\_RESULT}" \\  
            "\${SNYK\_GO\_RESULT}" \\  
            "\${SNYK\_LARAVEL\_RESULT}" \\  
            "\${SNYK\_CODE\_RESULT}"  
          do  
            case "\${status}" in  
              success\|skipped) ;;  
              \*)  
                echo "::error::Security check failed with status: \${status}"  
                exit 1  
                ;;  
            esac  
          done

Catatan untuk Google Doc yang sedang kamu buka: di panel navigasi dokumen terlihat beberapa bagian masih terpotong/duplikat dari iterasi sebelumnya—kamu bisa menempelkan daftar isi, struktur folder, dan blok `security-gate` di atas sebagai bagian penutup atau *master reference* sebelum merapikan heading-nya. 

Berikut draft checklist operasional & troubleshooting CI serta file YAML workflow final siap pakai (`.github/workflows/snyk-monorepo.yml`) yang sudah menyatukan:

* `changes` (path filter `dorny/paths-filter` untuk Go, Laravel, `.semgrep`, dan workflow)  
* `semgrep-rule-test` (unit test `semgrep --test` saat rule/workflow berubah)  
* `semgrep-go` & `semgrep-laravel` (scan terpisah per service \+ SARIF upload ke GitHub Security tab)  
* `snyk-go`, `snyk-laravel`, dan `snyk-code`  
* `security-gate` (aggregator versi final untuk *branch protection* / Ruleset)

### 1\. File YAML Workflow Final Siap Pakai (`.github/workflows/snyk-monorepo.yml`)

name: Snyk & Semgrep Security Scan (Monorepo)

on:  
  push:  
    branches: \[ "main", "develop" \]  
  pull\_request:  
    branches: \[ "main" \]

permissions:  
  contents: read

jobs:  
  changes:  
    name: Detect Changed Paths  
    runs-on: ubuntu-latest  
    outputs:  
      go: \${{ steps.filter.outputs.go }}  
      laravel: \${{ steps.filter.outputs.laravel }}  
      semgrep: \${{ steps.filter.outputs.semgrep }}  
      workflow: \${{ steps.filter.outputs.workflow }}  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Path filter  
        uses: dorny/paths-filter@v3  
        id: filter  
        with:  
          filters: \|  
            go:  
              \- 'services/go-api/\*\*'  
            laravel:  
              \- 'apps/laravel/\*\*'  
            semgrep:  
              \- '.semgrep/\*\*'  
            workflow:  
              \- '.github/workflows/\*\*'

  semgrep-rule-test:  
    name: Semgrep Rule Tests  
    needs: changes  
    if: \${{ needs.changes.outputs.semgrep \== 'true' \|\| needs.changes.outputs.workflow \== 'true' }}  
    runs-on: ubuntu-latest  
    container:  
      image: semgrep/semgrep  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Test Go security rules  
        run: semgrep \--test \--config .semgrep/go-security.yml .semgrep/tests/go-security

      \- name: Test Laravel security rules  
        run: semgrep \--test \--config .semgrep/laravel-security.yml .semgrep/tests/laravel-security

      \- name: Test secrets & JWT rules  
        run: semgrep \--test \--config .semgrep/secrets-jwt.yml .semgrep/tests/secrets-jwt

  semgrep-go:  
    name: Semgrep Go Scan  
    needs:  
      \- changes  
      \- semgrep-rule-test  
    permissions:  
      contents: read  
      security-events: write  
    if: \>-  
      always() &&  
      (needs.semgrep-rule-test.result \== 'success' \|\| needs.semgrep-rule-test.result \== 'skipped') &&  
      (needs.changes.outputs.go \== 'true' \|\| needs.changes.outputs.semgrep \== 'true' \|\| needs.changes.outputs.workflow \== 'true')  
    runs-on: ubuntu-latest  
    container:  
      image: semgrep/semgrep  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Run Semgrep Go (SARIF)  
        run: \|  
          semgrep scan \\  
            \--config .semgrep/go-security.yml \\  
            \--config .semgrep/secrets-jwt.yml \\  
            \--config p/golang \\  
            \--sarif \\  
            \--output semgrep-go.sarif \\  
            \--error \\  
            services/go-api

      \- name: Upload Go SARIF to GitHub Security  
        if: always()  
        uses: github/codeql-action/upload-sarif@v3  
        with:  
          sarif\_file: semgrep-go.sarif  
          category: semgrep-go

  semgrep-laravel:  
    name: Semgrep Laravel Scan  
    needs:  
      \- changes  
      \- semgrep-rule-test  
    permissions:  
      contents: read  
      security-events: write  
    if: \>-  
      always() &&  
      (needs.semgrep-rule-test.result \== 'success' \|\| needs.semgrep-rule-test.result \== 'skipped') &&  
      (needs.changes.outputs.laravel \== 'true' \|\| needs.changes.outputs.semgrep \== 'true' \|\| needs.changes.outputs.workflow \== 'true')  
    runs-on: ubuntu-latest  
    container:  
      image: semgrep/semgrep  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Run Semgrep Laravel (SARIF)  
        run: \|  
          semgrep scan \\  
            \--config .semgrep/laravel-security.yml \\  
            \--config .semgrep/secrets-jwt.yml \\  
            \--config p/php \\  
            \--sarif \\  
            \--output semgrep-laravel.sarif \\  
            \--error \\  
            apps/laravel

      \- name: Upload Laravel SARIF to GitHub Security  
        if: always()  
        uses: github/codeql-action/upload-sarif@v3  
        with:  
          sarif\_file: semgrep-laravel.sarif  
          category: semgrep-laravel

  snyk-go:  
    name: Snyk Go (SCA)  
    needs: changes  
    if: \${{ needs.changes.outputs.go \== 'true' \|\| needs.changes.outputs.workflow \== 'true' }}  
    runs-on: ubuntu-latest  
    defaults:  
      run:  
        working-directory: services/go-api  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Setup Go  
        uses: actions/setup-go@v5  
        with:  
          go-version: "1.23"  
          cache-dependency-path: services/go-api/go.sum

      \- name: Run Snyk Open Source (Go)  
        uses: snyk/actions/golang@master  
        env:  
          SNYK\_TOKEN: \${{ secrets.SNYK\_TOKEN }}  
        with:  
          args: \--severity-threshold=high

  snyk-laravel:  
    name: Snyk Laravel (Composer SCA)  
    needs: changes  
    if: \${{ needs.changes.outputs.laravel \== 'true' \|\| needs.changes.outputs.workflow \== 'true' }}  
    runs-on: ubuntu-latest  
    defaults:  
      run:  
        working-directory: apps/laravel  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Setup PHP & Composer  
        uses: shivammathur/setup-php@v2  
        with:  
          php-version: "8.3"  
          tools: composer  
          coverage: none

      \- name: Install dependencies (no dev)  
        run: composer install \--no-interaction \--prefer-dist \--no-progress \--no-dev

      \- name: Run Snyk Open Source (Composer)  
        uses: snyk/actions/composer@master  
        env:  
          SNYK\_TOKEN: \${{ secrets.SNYK\_TOKEN }}  
        with:  
          args: \--severity-threshold=high

  snyk-code:  
    name: Snyk Code (SAST)  
    needs: changes  
    if: \${{ needs.changes.outputs.go \== 'true' \|\| needs.changes.outputs.laravel \== 'true' \|\| needs.changes.outputs.workflow \== 'true' }}  
    runs-on: ubuntu-latest  
    steps:  
      \- name: Checkout code  
        uses: actions/checkout@v4

      \- name: Install Snyk CLI  
        uses: snyk/actions/setup@master

      \- name: Run Snyk Code Test  
        env:  
          SNYK\_TOKEN: \${{ secrets.SNYK\_TOKEN }}  
        run: snyk code test \--severity-threshold=high

  security-gate:  
    name: Security Gate (Branch Protection)  
    runs-on: ubuntu-latest  
    if: always()  
    needs:  
      \- changes  
      \- semgrep-rule-test  
      \- semgrep-go  
      \- semgrep-laravel  
      \- snyk-go  
      \- snyk-laravel  
      \- snyk-code  
    steps:  
      \- name: Evaluate security checks  
        shell: bash  
        env:  
          CHANGES\_RESULT: \${{ needs.changes.result }}  
          RULE\_TEST\_RESULT: \${{ needs.semgrep-rule-test.result }}  
          SEMGREP\_GO\_RESULT: \${{ needs.semgrep-go.result }}  
          SEMGREP\_LARAVEL\_RESULT: \${{ needs.semgrep-laravel.result }}  
          SNYK\_GO\_RESULT: \${{ needs.snyk-go.result }}  
          SNYK\_LARAVEL\_RESULT: \${{ needs.snyk-laravel.result }}  
          SNYK\_CODE\_RESULT: \${{ needs.snyk-code.result }}  
        run: \|  
          set \-euo pipefail  
          echo "changes=\${CHANGES\_RESULT}"  
          echo "semgrep-rule-test=\${RULE\_TEST\_RESULT}"  
          echo "semgrep-go=\${SEMGREP\_GO\_RESULT}"  
          echo "semgrep-laravel=\${SEMGREP\_LARAVEL\_RESULT}"  
          echo "snyk-go=\${SNYK\_GO\_RESULT}"  
          echo "snyk-laravel=\${SNYK\_LARAVEL\_RESULT}"  
          echo "snyk-code=\${SNYK\_CODE\_RESULT}"

          for status in \\  
            "\${CHANGES\_RESULT}" \\  
            "\${RULE\_TEST\_RESULT}" \\  
            "\${SEMGREP\_GO\_RESULT}" \\  
            "\${SEMGREP\_LARAVEL\_RESULT}" \\  
            "\${SNYK\_GO\_RESULT}" \\  
            "\${SNYK\_LARAVEL\_RESULT}" \\  
            "\${SNYK\_CODE\_RESULT}"  
          do  
            case "\${status}" in  
              success\|skipped) ;;  
              \*)  
                echo "::error::Security check failed with status: \${status}"  
                exit 1  
                ;;  
            esac  
          done

### **2\. Draft Checklist Operasional**

* **Pra-rilis / Setup awal**  
  * Tambahkan secret SNYK\_TOKEN di **Settings \> Secrets and variables \> Actions**.  
  * Impor ruleset-main-security-gate.json dan pastikan *required status check* menunjuk tepat ke **Security Gate (Branch Protection)**.  
  * Pastikan file .github/dependabot.yml aktif untuk gomod, composer, npm, dan github-actions.  
* **Saat mengubah aturan .semgrep/**  
  * Jalankan semgrep \--test secara lokal pada go-security.yml, laravel-security.yml, dan secrets-jwt.yml sebelum buka PR.  
  * Verifikasi kasus positif (ruleid) dan negatif (ok) agar tidak memicu *false positive* massal.  
* **Review PR & rilis**  
  * Tinjau temuan di tab **Security \> Code scanning alerts** (terpisah berdasarkan kategori semgrep-go dan semgrep-laravel).  
  * Jangan *bypass* Security Gate (Branch Protection) kecuali untuk *hotfix* darurat dengan persetujuan tertulis dan tiket tindak lanjut.

### **3\. Troubleshooting CI**

| Gejala / Error | Penyebab Umum | Tindakan Perbaikan |
| :---- | :---- | :---- |
| **Security Gate tertahan Pending / tidak muncul di Ruleset** | Nama context di Ruleset tidak sama persis atau workflow gagal sebelum needs terpenuhi | Samakan konteks ke Security Gate (Branch Protection) dan cek log job changes |
| **Upload SARIF gagal (403 / resource not accessible)** | *Job* tidak punya security-events: write atau repo *private* tanpa fitur Code Scanning aktif | Pastikan permissions.security-events: write ada di semgrep-go & semgrep-laravel |
| **semgrep-rule-test gagal pada PR kode biasa** | Salah penempatan *path filter* atau nama file uji tidak cocok dengan *rule* | Cek paths-filter untuk .semgrep/\*\* dan pastikan komentar ruleid / ok sesuai id aturan |
| **snyk-laravel gagal saat composer install** | Paket privat butuh auth atau *lock file* tidak sinkron | Tambahkan kredensial Composer via *secret* CI atau jalankan composer validate / sinkronkan composer.lock |
| **Terlalu banyak *false positive* pada JWT/secret** | *Fixture* uji atau *seed* data tidak dikecualikan | Tambahkan pola/direktori ke paths.exclude pada .semgrep/secrets-jwt.yml |

### 

### **Ringkasan Perbaikan di Versi V2**

* **Penghapusan duplikasi & potongan YAML:** Menyatukan semua bagian ke dalam 9 bab berurutan dengan satu workflow final (`semgrep-rule-test`, `semgrep-go`, `semgrep-laravel`, SARIF upload, Snyk SCA/SAST, dan `security-gate`).  
* **Konsistensi nama *job* & gate:** Blok `security-gate` diselaraskan dengan *job* aktif (`semgrep-go` dan `semgrep-laravel`), menggantikan referensi lama ke `semgrep-scan`.  
* **Struktur siap pakai:** Menyertakan daftar isi, struktur folder final, konfigurasi Dependabot, aturan & unit test Semgrep, GitHub Ruleset JSON, serta checklist dan tabel *troubleshooting*.

