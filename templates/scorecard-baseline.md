# Codebase Health Scorecard (Template Fase 0)

Gunakan tabel ini untuk mencatat hasil audit awal dari `scripts/phase0_audit.py` sebelum menerapkan gate ketat di CI/CD.

## Definisi Status
- **Healthy:** Build/compile sukses, tes lolos, lockfile valid, tidak ada secret bocor atau CVE High/Critical.
- **Remediation:** Aplikasi masih berjalan/compile, tetapi ada warning (lockfile belum sinkron, `.env.example` kurang lengkap, atau ada temuan CVE/SAST yang sedang ditangani).
- **Quarantined / Deprecated:** Codebase gagal *compile/build*, dependensi rusak berat, atau tidak terpakai — diisolasi agar tidak menghambat rilis layanan sehat.

## Daftar Layanan / Proyek

| Layanan / Folder | Bahasa / Stack | Target (Web/API/Desktop) | Status Build & Test | Status Keamanan (SAST/SCA/Secret) | Scorecard | PIC & Tenggat |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `services/go-api` | Go | API | Pass / Fail | Pass / Fail | `Healthy` / `Remediation` | - |
| `apps/laravel` | PHP Laravel + Vite | Web | Pass / Fail | Pass / Fail | `Healthy` / `Remediation` | - |
| `apps/web-frontend` | TypeScript / React | Web | Pass / Fail | Pass / Fail | `Healthy` / `Remediation` | - |
| `services/ml-worker` | Python | Worker | Pass / Fail | Pass / Fail | `Healthy` / `Remediation` | - |
