# Panduan Setup Fase 1 (Lokal / Desktop Guardrails)

Template di folder ini adalah lapisan **Lokal / Desktop** dari arsitektur **Hybrid** agar kode rusak, *secret* bocor, dan pola celah AI tertangkap sebelum di-*commit*.

## 1. Instalasi CLI Lokal (Windows / macOS / Linux)

### Windows (winget / pip)
```powershell
winget install Gitleaks.Gitleaks
winget install AquaSecurity.Trivy
python -m pip install --user pre-commit semgrep
```

### macOS / Linux (Homebrew / pip)
```bash
brew install gitleaks trivy pre-commit
python3 -m pip install --user semgrep
```

## 2. Aktivasi di Repositori Target

Salin isi folder ini ke root repositori target Anda (`.pre-commit-config.yaml`, `.gitleaks.toml`, `.vscode/extensions.json`), lalu jalankan:

```bash
pre-commit install
pre-commit run --all-files
```

> Catatan: Hook `semgrep-local` membaca folder `.semgrep/` yang sama dengan GitHub Actions CI sehingga aturan lokal dan web tetap 100% sinkron.
