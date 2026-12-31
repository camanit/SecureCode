# Fase 4 — Kontrak Kesehatan & Keamanan Hybrid (Lokal & CI)
# Salin ke root repositori target (opsional: sesuaikan perintah per bahasa).

.PHONY: audit secrets sast sca check

audit:
	@echo "[Hybrid] Menjalankan Phase 0 Polyglot Audit (env-parity, lockfile, syntax)..."
	@python3 scripts/phase0_audit.py . --out-dir . || python scripts/phase0_audit.py . --out-dir .

secrets:
	@echo "[Hybrid] Menjalankan Gitleaks Secret Scan..."
	@gitleaks detect --source . --config .gitleaks.toml --redact

sast:
	@echo "[Hybrid] Menjalankan Semgrep Rule Tests & SAST..."
	@for cfg in .semgrep/*.yml; do \
		name=$$(basename "$$cfg" .yml); \
		if [ -d ".semgrep/tests/$$name" ]; then \
			for tf in ".semgrep/tests/$$name"/*; do \
				[ -f "$$tf" ] && semgrep --test --config "$$cfg" "$$tf"; \
			done; \
		fi; \
	done
	@semgrep scan --config .semgrep --config p/default --config p/secrets --error

sca:
	@echo "[Hybrid] Menjalankan Trivy FS (SCA + Misconfig)..."
	@trivy fs --severity HIGH,CRITICAL --exit-code 1 .

check: audit secrets sast sca
	@echo "[OK] Seluruh pemeriksaan Hybrid lokal lulus."
