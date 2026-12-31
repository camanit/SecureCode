#!/usr/bin/env python3
"""
Fase 7 — Intelligent Remediation Engine (Offline Playbook + 1-Click Safe Fix + Optional BYOK AI).

Pure Python standard library (zero external packages) so it bundles cleanly into SecureCodeAudit.exe
and also runs in CLI / GitHub Actions with or without an AI API key.
"""

from __future__ import annotations

import difflib
import json
import os
import re
import shutil
import subprocess
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import phase0_audit

REDACTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("PRIVATE_KEY", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----")),
    ("AWS_KEY", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GH_TOKEN", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    (
        "KEY_VALUE_SECRET",
        re.compile(r"(?i)(\b(?:api[_-]?key|secret[_-]?key|access[_-]?token|auth[_-]?token|client[_-]?secret|password|jwt[_-]?secret|token_encryption_key)\b\s*[:=]\s*['\"]?)([^'\"\s\r\n]{6,})(['\"]?)"),
    ),
]


@dataclass
class AIConfig:
    provider: str = "none"  # none | gemini | ollama | openai_compatible
    api_key: str = ""
    model: str = "gemini-2.5-flash"
    base_url: str = "http://localhost:11434/v1"
    language: str = "id"  # id | en


@dataclass
class FindingItem:
    id: str
    severity: str  # HIGH | WARN | INFO
    category: str  # env-parity | lockfile | secret | sast | sca | syntax | tooling
    title: str
    target_path: str
    detail: str
    offline_steps: list[str] = field(default_factory=list)
    auto_fix_action: str = ""  # sync_env | install_guardrails | npm_audit_fix | ""


def get_app_data_dir() -> Path:
    if os.name == "nt":
        base = Path(os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming")))
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config")))
    app_dir = base / "SecureCode"
    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir


def load_ai_config() -> AIConfig:
    cfg_path = get_app_data_dir() / "config.json"
    cfg = AIConfig()
    if cfg_path.exists():
        try:
            raw = json.loads(cfg_path.read_text(encoding="utf-8"))
            cfg = AIConfig(
                provider=raw.get("provider", "none"),
                api_key=raw.get("api_key", ""),
                model=raw.get("model", "gemini-2.5-flash"),
                base_url=raw.get("base_url", "http://localhost:11434/v1"),
                language=raw.get("language", "id"),
            )
        except Exception:
            pass
    # Fallback to environment variables for CLI/CI usage
    if not cfg.api_key:
        if cfg.provider == "gemini" or (cfg.provider == "none" and os.environ.get("GEMINI_API_KEY")):
            env_key = os.environ.get("GEMINI_API_KEY", "")
            if env_key:
                cfg.api_key = env_key
                if cfg.provider == "none":
                    cfg.provider = "gemini"
        elif cfg.provider == "openai_compatible" or (cfg.provider == "none" and os.environ.get("OPENAI_API_KEY")):
            env_key = os.environ.get("OPENAI_API_KEY", "")
            if env_key:
                cfg.api_key = env_key
                if cfg.provider == "none":
                    cfg.provider = "openai_compatible"
    return cfg


def save_ai_config(cfg: AIConfig) -> Path:
    cfg_path = get_app_data_dir() / "config.json"
    cfg_path.write_text(json.dumps(asdict(cfg), indent=2), encoding="utf-8")
    return cfg_path


def redact_secrets(text: str) -> str:
    """Mask secret tokens, private keys, and sensitive assignments before any external AI call."""
    masked = text
    for label, pattern in REDACTION_PATTERNS:
        if label == "KEY_VALUE_SECRET":
            masked = pattern.sub(r"\1[REDACTED_SECRET]\3", masked)
        else:
            masked = pattern.sub(f"[REDACTED_{label}]", masked)
    return masked


def load_knowledge_memory() -> dict[str, Any]:
    mem_path = get_app_data_dir() / "knowledge.json"
    if mem_path.exists():
        try:
            return json.loads(mem_path.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_knowledge_entry(key: str, solution_note: str) -> None:
    mem_path = get_app_data_dir() / "knowledge.json"
    mem = load_knowledge_memory()
    mem[key] = {
        "solution": solution_note,
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }
    mem_path.write_text(json.dumps(mem, indent=2), encoding="utf-8")


def create_snapshot(file_path: Path) -> Path | None:
    if not file_path.exists() or not file_path.is_file():
        return None
    snap_dir = get_app_data_dir() / "snapshots"
    snap_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    snap_file = snap_dir / f"{file_path.name}.{stamp}.bak"
    shutil.copy2(file_path, snap_file)
    index_path = snap_dir / "latest.json"
    history: list[dict[str, str]] = []
    if index_path.exists():
        try:
            history = json.loads(index_path.read_text(encoding="utf-8"))
        except Exception:
            history = []
    history.append({"original": str(file_path.resolve()), "snapshot": str(snap_file.resolve())})
    index_path.write_text(json.dumps(history[-30:], indent=2), encoding="utf-8")
    return snap_file


def restore_last_snapshot() -> tuple[bool, str]:
    index_path = get_app_data_dir() / "snapshots" / "latest.json"
    if not index_path.exists():
        return False, "Belum ada snapshot backup yang tersimpan."
    try:
        history = json.loads(index_path.read_text(encoding="utf-8"))
    except Exception:
        return False, "File indeks snapshot tidak valid."
    if not history:
        return False, "Riwayat snapshot kosong."
    last = history.pop()
    orig = Path(last["original"])
    snap = Path(last["snapshot"])
    if not snap.exists():
        return False, f"File snapshot tidak ditemukan: {snap}"
    orig.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(snap, orig)
    index_path.write_text(json.dumps(history, indent=2), encoding="utf-8")
    return True, f"Rollback berhasil mengembalikan {orig} dari {snap.name}."


def build_offline_findings(
    target: Path,
    tools: dict[str, bool],
    global_checks: list[phase0_audit.CheckResult],
    components: list[phase0_audit.ComponentReport],
    lang: str = "id",
) -> list[FindingItem]:
    """Convert Phase 0 audit outputs into actionable offline remediation items."""
    is_en = lang == "en"
    findings: list[FindingItem] = []
    mem = load_knowledge_memory()

    missing_tools = [t for t in ("gitleaks", "semgrep", "trivy", "pre-commit") if not tools.get(t)]
    if missing_tools:
        findings.append(
            FindingItem(
                id="missing-cli-tools",
                severity="INFO",
                category="tooling",
                title=(
                    f"Missing local CLI tools ({', '.join(missing_tools)})"
                    if is_en
                    else f"CLI lokal belum lengkap ({', '.join(missing_tools)})"
                ),
                target_path=str(target),
                detail=(
                    f"The following tools are missing from PATH: {', '.join(missing_tools)}."
                    if is_en
                    else f"Tool berikut berstatus Missing: {', '.join(missing_tools)}."
                ),
                offline_steps=[
                    "Windows: winget install Gitleaks.Gitleaks AquaSecurity.Trivy",
                    "Python CLI: python -m pip install --user pre-commit semgrep",
                    (
                        "Restart the terminal or app after installation so PATH refreshes."
                        if is_en
                        else "Restart terminal / aplikasi setelah instalasi agar PATH ter-refresh."
                    ),
                ],
            )
        )

    for chk in global_checks:
        if chk.status in {"WARN", "FAIL"}:
            steps = [
                "Inspect the finding details and fix the affected file before committing."
                if is_en
                else "Periksa detail temuan dan perbaiki file terkait sebelum commit."
            ]
            if chk.name == "gitleaks-baseline":
                steps = (
                    [
                        "Run: gitleaks detect --source . --config .gitleaks.toml --redact --verbose",
                        "If it is a real secret: remove from code, move to .env, and rotate the key.",
                        "If it is a test dummy/placeholder: add a safe allowlist entry in .gitleaks.toml.",
                    ]
                    if is_en
                    else [
                        "Jalankan: gitleaks detect --source . --config .gitleaks.toml --redact --verbose",
                        "Jika secret asli: hapus dari kode, pindahkan ke .env, dan rotasi key tersebut.",
                        "Jika dummy test/placeholder: tambahkan pola/path aman ke .gitleaks.toml [allowlist].",
                    ]
                )
            elif chk.name == "merge-conflicts":
                steps = [
                    "Open files with <<<<<<< / >>>>>>> markers and resolve the merge conflict."
                    if is_en
                    else "Buka file yang tercatat memiliki marker <<<<<<< / >>>>>>> dan selesaikan konflik merge."
                ]
            elif chk.name == "json-syntax":
                steps = [
                    "Fix invalid JSON syntax (trailing commas, unclosed quotes) in the reported file."
                    if is_en
                    else "Perbaiki sintaks JSON (koma berlebih, kutip tidak tertutup) pada file yang tercatat."
                ]
            findings.append(
                FindingItem(
                    id=f"global-{chk.name}",
                    severity="HIGH" if chk.status == "FAIL" else "WARN",
                    category="secret" if "secret" in chk.name or "gitleaks" in chk.name else "syntax",
                    title=f"Global Check {chk.name}: {chk.status}",
                    target_path=str(target),
                    detail=chk.detail,
                    offline_steps=steps,
                )
            )

    for comp in components:
        rel = os.path.relpath(comp.path, target)
        if comp.missing_env_keys:
            findings.append(
                FindingItem(
                    id=f"env-{rel}",
                    severity="WARN",
                    category="env-parity",
                    title=(
                        f"Missing env parity in {rel} ({len(comp.missing_env_keys)} keys)"
                        if is_en
                        else f"Env Parity kurang di {rel} ({len(comp.missing_env_keys)} key)"
                    ),
                    target_path=str(Path(comp.path)),
                    detail=(
                        f"Referenced in code but missing from .env.example: {', '.join(comp.missing_env_keys)}"
                        if is_en
                        else f"Variabel dipakai di kode tetapi belum ada di .env.example: {', '.join(comp.missing_env_keys)}"
                    ),
                    offline_steps=(
                        [
                            "Add these variables to .env.example using safe placeholder values.",
                            "Or click 'Sync .env.example' above to append them automatically.",
                        ]
                        if is_en
                        else [
                            "Tambahkan variabel tersebut ke .env.example dengan nilai placeholder aman.",
                            "Atau klik tombol 'Sync .env.example' untuk menambahkan otomatis.",
                        ]
                    ),
                    auto_fix_action="sync_env",
                )
            )
        for chk in comp.checks:
            if chk.status == "FAIL":
                steps = [
                    f"Run local checks inside {rel} to inspect the full stack trace."
                    if is_en
                    else f"Jalankan check lokal di {rel} untuk melihat stack trace lengkap."
                ]
                if chk.name == "ts-typecheck":
                    steps = [
                        f"Open {rel} and run `npx tsc --noEmit` to fix TypeScript errors."
                        if is_en
                        else f"Buka folder {rel} dan jalankan `npx tsc --noEmit` untuk memperbaiki error TypeScript."
                    ]
                elif chk.name == "python-compileall":
                    steps = [
                        f"Fix Python syntax errors in {rel} and verify with `python -m compileall .`."
                        if is_en
                        else f"Perbaiki error sintaks Python di {rel} lalu uji dengan `python -m compileall .`."
                    ]
                elif chk.name == "php-syntax":
                    steps = [
                        f"Check PHP files in {rel} with `php -l <file>`."
                        if is_en
                        else f"Periksa file PHP di {rel} menggunakan `php -l <file>`."
                    ]
                findings.append(
                    FindingItem(
                        id=f"fail-{rel}-{chk.name}",
                        severity="HIGH",
                        category="syntax",
                        title=(f"{chk.name} failed in {rel}" if is_en else f"{chk.name} gagal di {rel}"),
                        target_path=str(Path(comp.path)),
                        detail=chk.detail or "Check returned FAIL.",
                        offline_steps=steps,
                    )
                )
            elif chk.name == "lockfile" and chk.status == "WARN":
                findings.append(
                    FindingItem(
                        id=f"lock-{rel}",
                        severity="WARN",
                        category="lockfile",
                        title=(f"Missing lockfile in {rel}" if is_en else f"Lockfile belum ada di {rel}"),
                        target_path=str(Path(comp.path)),
                        detail=chk.detail,
                        offline_steps=[
                            f"Generate lockfile ({comp.lockfile_expected}) in {rel} (e.g. npm install / composer install / go mod tidy)."
                            if is_en
                            else f"Generate lockfile ({comp.lockfile_expected}) di {rel} (mis. npm install / composer install / go mod tidy)."
                        ],
                    )
                )

    has_ci = (target / ".github" / "workflows" / "security-and-quality-gate.yml").exists()
    has_precommit = (target / ".pre-commit-config.yaml").exists()
    if not (has_ci and has_precommit):
        findings.append(
            FindingItem(
                id="missing-hybrid-guardrails",
                severity="INFO",
                category="tooling",
                title=(
                    "Hybrid Guardrails templates not yet installed in target repo"
                    if is_en
                    else "Template Hybrid Guardrails belum terpasang lengkap di repo target"
                ),
                target_path=str(target),
                detail=f".pre-commit-config.yaml={has_precommit}, security-and-quality-gate.yml={has_ci}",
                offline_steps=(
                    [
                        "Copy Phase 1-6 configs (.pre-commit-config.yaml, .gitleaks.toml, .semgrep/, .github/workflows/) into target repo.",
                        "Or click 'Install Hybrid Guardrails' in the Remediation bar above.",
                    ]
                    if is_en
                    else [
                        "Salin konfigurasi Fase 1–6 (.pre-commit-config.yaml, .gitleaks.toml, .semgrep/, .github/workflows/) ke repo target.",
                        "Atau klik tombol 'Pasang Guardrails Hybrid' di panel Solusi.",
                    ]
                ),
                auto_fix_action="install_guardrails",
            )
        )

    for item in findings:
        if item.id in mem:
            prefix = "[Local Solution Memory]" if is_en else "[Memori Solusi Lokal]"
            item.offline_steps.append(f"{prefix} {mem[item.id]['solution']}")

    return findings


def sync_env_example(target: Path, components: list[phase0_audit.ComponentReport]) -> tuple[bool, str]:
    """Safely append missing environment variable placeholders to root .env.example."""
    missing: set[str] = set()
    for comp in components:
        missing.update(comp.missing_env_keys)
    if not missing:
        return True, "Tidak ada variabel env yang kurang — .env.example sudah sinkron."

    env_file = target / ".env.example"
    existing_text = ""
    defined: set[str] = set()
    if env_file.exists():
        create_snapshot(env_file)
        existing_text = env_file.read_text(encoding="utf-8", errors="ignore")
        for line in existing_text.splitlines():
            s = line.strip()
            if s and not s.startswith("#") and "=" in s:
                defined.add(s.split("=", 1)[0].strip())

    to_add = sorted(missing - defined)
    if not to_add:
        return True, "Seluruh variabel sudah tercantum di .env.example."

    addition_lines = ["", "# Added automatically by SecureCode Env-Parity Sync"]
    for key in to_add:
        addition_lines.append(f"{key}=replace-with-{key.lower()}")

    new_text = existing_text.rstrip() + "\n" + "\n".join(addition_lines) + "\n"
    env_file.write_text(new_text.lstrip("\n"), encoding="utf-8")
    save_knowledge_entry("env-parity", f"Synced {len(to_add)} keys to .env.example")
    return True, f"Berhasil menambahkan {len(to_add)} variabel ke {env_file} (backup snapshot tersimpan)."


def install_hybrid_guardrails(target: Path, templates_root: Path) -> tuple[bool, str]:
    """Copy non-destructively Fase 1-6 starter templates into target repository."""
    fase1 = templates_root / "fase-1-lokal"
    fase26 = templates_root / "fase-2-6-ci"
    if not fase1.exists() or not fase26.exists():
        return False, f"Folder templates tidak ditemukan di: {templates_root}"

    copied: list[str] = []
    skipped: list[str] = []
    for src_base in (fase1, fase26):
        for src_file in src_base.rglob("*"):
            if not src_file.is_file() or src_file.name == "README.md":
                continue
            rel = src_file.relative_to(src_base)
            dst_file = target / rel
            if dst_file.exists():
                skipped.append(str(rel))
                continue
            dst_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_file, dst_file)
            copied.append(str(rel))

    return True, f"Selesai memasang template Hybrid: {len(copied)} file baru disalin, {len(skipped)} file sudah ada (dipertahankan)."


def run_safe_audit_fix(target: Path) -> tuple[bool, str]:
    """Run ecosystem-safe dependency audit fix (non-breaking) with captured output."""
    if (target / "package.json").exists():
        rc, out = phase0_audit.run_cmd(["npm", "audit", "fix"], target, timeout=180)
        return (rc in (0, 1)), f"npm audit fix selesai (exit={rc}):\n{out[:1200]}"
    if (target / "go.mod").exists():
        rc, out = phase0_audit.run_cmd(["go", "mod", "tidy"], target, timeout=180)
        return rc == 0, f"go mod tidy selesai (exit={rc}):\n{out[:1200]}"
    return False, "Tidak ditemukan package.json atau go.mod di root target untuk auto package fix."


def _read_code_context(path: Path, max_chars: int = 8000) -> str:
    if not path.exists() or not path.is_file():
        return ""
    raw = path.read_text(encoding="utf-8", errors="ignore")
    redacted = redact_secrets(raw)
    if len(redacted) > max_chars:
        return redacted[:max_chars] + "\n... [TRUNCATED]"
    return redacted


def _http_post_json(url: str, payload: dict[str, Any], headers: dict[str, str], timeout: int = 60) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **headers}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {body[:500]}") from exc


def request_ai_remediation(
    cfg: AIConfig,
    finding: FindingItem,
    context_file: Path | None = None,
) -> dict[str, str]:
    """
    Ask optional BYOK AI (Gemini / Ollama / OpenAI-compatible) for remediation notes + optional safe code patch.
    Always applies Secret Redaction Guard before sending any code snippet.
    """
    if cfg.provider == "none":
        raise ValueError("Mode AI saat ini 'none' (Offline). Pilih provider di tab Pengaturan AI bila ingin memakai AI.")
    if cfg.provider in {"gemini", "openai_compatible"} and not cfg.api_key:
        raise ValueError("API Key belum diisi. Isi API Key di tab Pengaturan AI atau set env var GEMINI_API_KEY.")

    snippet = _read_code_context(context_file) if context_file else ""
    safe_detail = redact_secrets(finding.detail)

    reply_lang = "English" if cfg.language == "en" else "Bahasa Indonesia"
    prompt = (
        f"You are a Senior DevSecOps Engineer. Provide a concise, accurate solution in {reply_lang} for this finding.\n"
        "Respond ONLY in valid JSON with fields:\n"
        '{"explanation": "...", "steps": ["..."], "old_code": "", "new_code": ""}\n'
        "If no direct code edit is needed, leave old_code and new_code as empty strings.\n"
        "If suggesting a code patch, old_code MUST match the snippet verbatim.\n\n"
        f"Finding: {finding.title}\n"
        f"Category: {finding.category}\n"
        f"Path: {finding.target_path}\n"
        f"Detail: {safe_detail}\n"
    )
    if snippet:
        prompt += f"\nCuplikan File (sudah disensor secret):\n```\n{snippet}\n```\n"

    raw_text = ""
    if cfg.provider == "gemini":
        model = cfg.model or "gemini-2.5-flash"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={cfg.api_key}"
        resp = _http_post_json(
            url,
            {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"},
            },
            headers={},
        )
        candidates = resp.get("candidates", [])
        if not candidates:
            raise RuntimeError(f"Respons Gemini kosong: {resp}")
        parts = candidates[0].get("content", {}).get("parts", [])
        raw_text = "".join(p.get("text", "") for p in parts)
    else:
        base = (cfg.base_url or "http://localhost:11434/v1").rstrip("/")
        url = f"{base}/chat/completions"
        headers = {"Authorization": f"Bearer {cfg.api_key}"} if cfg.api_key else {}
        model = cfg.model or ("qwen2.5-coder" if cfg.provider == "ollama" else "gpt-4o-mini")
        resp = _http_post_json(
            url,
            {
                "model": model,
                "temperature": 0.2,
                "messages": [{"role": "user", "content": prompt}],
            },
            headers=headers,
        )
        choices = resp.get("choices", [])
        if not choices:
            raise RuntimeError(f"Respons AI kosong: {resp}")
        raw_text = choices[0].get("message", {}).get("content", "")

    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.DOTALL).strip()

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        return {"explanation": cleaned, "steps": "", "old_code": "", "new_code": "", "diff": ""}

    old_code = parsed.get("old_code", "") or ""
    new_code = parsed.get("new_code", "") or ""
    diff_text = ""
    if old_code and new_code and context_file and context_file.exists():
        orig = context_file.read_text(encoding="utf-8", errors="ignore")
        if old_code in orig:
            updated = orig.replace(old_code, new_code, 1)
            diff_text = "".join(
                difflib.unified_diff(
                    orig.splitlines(keepends=True),
                    updated.splitlines(keepends=True),
                    fromfile=f"a/{context_file.name}",
                    tofile=f"b/{context_file.name}",
                )
            )
    steps_val = parsed.get("steps", [])
    if isinstance(steps_val, list):
        steps_str = "\n".join(f"- {s}" for s in steps_val)
    else:
        steps_str = str(steps_val)

    return {
        "explanation": str(parsed.get("explanation", "")),
        "steps": steps_str,
        "old_code": old_code,
        "new_code": new_code,
        "diff": diff_text,
    }


def apply_patch_and_verify(file_path: Path, old_code: str, new_code: str, target_root: Path) -> tuple[bool, str]:
    """Snapshot file, apply exact replacement, and run quick syntax/security verification."""
    if not file_path.exists():
        return False, f"File tidak ditemukan: {file_path}"
    content = file_path.read_text(encoding="utf-8", errors="ignore")
    if not old_code or old_code not in content:
        return False, "Blok old_code tidak cocok persis dengan isi file saat ini."

    snap = create_snapshot(file_path)
    updated = content.replace(old_code, new_code, 1)
    file_path.write_text(updated, encoding="utf-8")

    # Closed-loop verify-after-fix
    verify_logs: list[str] = []
    suffix = file_path.suffix.lower()
    if suffix == ".py":
        rc, out = phase0_audit.run_cmd([os.sys.executable, "-m", "py_compile", str(file_path)], target_root)
        verify_logs.append(f"py_compile exit={rc} {out}".strip())
        if rc != 0:
            return False, f"Patch diterapkan (snapshot: {snap}), tetapi verifikasi syntax gagal:\n" + "\n".join(verify_logs)
    elif suffix == ".php" and shutil.which("php"):
        rc, out = phase0_audit.run_cmd(["php", "-l", str(file_path)], target_root)
        verify_logs.append(f"php -l exit={rc} {out}".strip())
        if rc != 0:
            return False, f"Patch diterapkan (snapshot: {snap}), tetapi verifikasi php -l gagal:\n" + "\n".join(verify_logs)

    if shutil.which("semgrep") and (target_root / ".semgrep").exists():
        rc, out = phase0_audit.run_cmd(
            ["semgrep", "scan", "--config", str(target_root / ".semgrep"), "--error", "--quiet", str(file_path)],
            target_root,
        )
        verify_logs.append(f"semgrep exit={rc} {out}".strip())
        if rc != 0:
            return False, f"Patch diterapkan (snapshot: {snap}), tetapi Semgrep masih mendeteksi temuan:\n" + "\n".join(verify_logs)

    return True, f"Patch diterapkan & lolos verifikasi! Snapshot backup: {snap.name if snap else '-'}\n" + "\n".join(verify_logs)


def test_ai_connection(cfg: AIConfig) -> tuple[bool, str]:
    """Verify AI provider connectivity without exposing any repository code."""
    if cfg.provider == "none":
        return True, "Mode Offline aktif (tidak memakai API AI)."
    if cfg.provider in {"gemini", "openai_compatible"} and not cfg.api_key:
        return False, "API Key belum diisi."

    try:
        if cfg.provider == "gemini":
            model = cfg.model or "gemini-2.5-flash"
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={cfg.api_key}"
            _http_post_json(
                url,
                {"contents": [{"parts": [{"text": "Reply with OK"}]}], "generationConfig": {"maxOutputTokens": 8}},
                headers={},
                timeout=20,
            )
            return True, f"Koneksi Gemini ({model}) berhasil!"
        base = (cfg.base_url or "http://localhost:11434/v1").rstrip("/")
        url = f"{base}/chat/completions"
        headers = {"Authorization": f"Bearer {cfg.api_key}"} if cfg.api_key else {}
        model = cfg.model or ("qwen2.5-coder" if cfg.provider == "ollama" else "gpt-4o-mini")
        _http_post_json(
            url,
            {"model": model, "max_tokens": 8, "messages": [{"role": "user", "content": "Reply with OK"}]},
            headers=headers,
            timeout=20,
        )
        return True, f"Koneksi {cfg.provider} ({model}) berhasil!"
    except Exception as exc:
        return False, f"Gagal terhubung ke {cfg.provider}: {exc}"
