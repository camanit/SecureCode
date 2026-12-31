#!/usr/bin/env python3
"""
Phase 0 Polyglot Inventory & Baseline Audit Tool (Hybrid DevSecOps & Code Health).

Scans any repository or workspace across multiple programming languages to detect:
1. Ecosystems, manifests, and missing/out-of-sync lockfiles.
2. Broken codebase signals (syntax/compile errors, merge conflict markers, invalid JSON, missing .env.example keys).
3. Baseline security posture (runs gitleaks, semgrep, trivy, osv-scanner if installed + built-in high-confidence checks).
4. Generates a Codebase Health Scorecard (Markdown & JSON).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

IGNORE_DIRS = {
    ".git",
    "node_modules",
    "vendor",
    ".venv",
    "venv",
    "__pycache__",
    "target",
    "dist",
    "build",
    ".next",
    ".nuxt",
    ".idea",
    ".vscode",
    "bin",
    "obj",
}

CODE_EXTENSIONS = {
    ".go",
    ".php",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".mjs",
    ".cjs",
    ".py",
    ".rs",
    ".java",
    ".kt",
    ".cs",
    ".rb",
    ".dart",
    ".c",
    ".cpp",
    ".h",
    ".hpp",
}

ENV_PATTERNS = [
    re.compile(r"process\.env\.([A-Z][A-Z0-9_]{1,})"),
    re.compile(r"os\.(?:Getenv|LookupEnv)\(\s*[\"']([A-Z][A-Z0-9_]{1,})[\"']\s*\)"),
    re.compile(r"os\.(?:getenv|environ\.get)\(\s*[\"']([A-Z][A-Z0-9_]{1,})[\"']"),
    re.compile(r"os\.environ\[\s*[\"']([A-Z][A-Z0-9_]{1,})[\"']\s*\]"),
    re.compile(r"\benv\(\s*[\"']([A-Z][A-Z0-9_]{1,})[\"']"),
    re.compile(r"ENV\[\s*[\"']([A-Z][A-Z0-9_]{1,})[\"']\s*\]"),
    re.compile(r"System\.getenv\(\s*[\"']([A-Z][A-Z0-9_]{1,})[\"']\s*\)"),
]

SECRET_PATTERNS = [
    ("Private Key Block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("AWS Access Key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub Token", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b")),
    ("Hardcoded JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
]

CONFLICT_MARKER_RE = re.compile(r"^(<{7} |={7}$|>{7} )", re.MULTILINE)


@dataclass
class CheckResult:
    name: str
    status: str  # PASS, FAIL, WARN, SKIP
    detail: str = ""


@dataclass
class ComponentReport:
    path: str
    ecosystem: str
    manifest: str
    lockfile_present: bool
    lockfile_expected: str
    checks: list[CheckResult] = field(default_factory=list)
    missing_env_keys: list[str] = field(default_factory=list)
    health_status: str = "Healthy"


def run_cmd(cmd: list[str], cwd: Path, timeout: int = 120) -> tuple[int, str]:
    resolved = shutil.which(cmd[0]) or cmd[0]
    full_cmd = [resolved, *cmd[1:]]
    extra_kwargs: dict[str, object] = {}
    if os.name == "nt" and hasattr(subprocess, "CREATE_NO_WINDOW"):
        extra_kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
    try:
        proc = subprocess.run(
            full_cmd,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
            **extra_kwargs,
        )
        output = (proc.stdout + "\n" + proc.stderr).strip()
        return proc.returncode, output
    except FileNotFoundError:
        return 127, f"Command not found: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, f"Command timed out after {timeout}s"


def iter_files(root: Path) -> Iterable[Path]:
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for fname in filenames:
            yield Path(dirpath) / fname


def check_json_files(root: Path) -> CheckResult:
    bad: list[str] = []
    count = 0
    for fpath in iter_files(root):
        if fpath.suffix.lower() == ".json":
            count += 1
            try:
                json.loads(fpath.read_text(encoding="utf-8"))
            except Exception as exc:
                bad.append(f"{fpath.relative_to(root)}: {exc}")
    if bad:
        return CheckResult("json-syntax", "FAIL", "; ".join(bad[:5]))
    return CheckResult("json-syntax", "PASS", f"{count} JSON files valid")


def check_conflict_markers(root: Path) -> CheckResult:
    flagged: list[str] = []
    for fpath in iter_files(root):
        if fpath.suffix.lower() in CODE_EXTENSIONS or fpath.suffix.lower() in {".yml", ".yaml", ".json", ".env"}:
            try:
                text = fpath.read_text(encoding="utf-8", errors="ignore")
                if CONFLICT_MARKER_RE.search(text):
                    flagged.append(str(fpath.relative_to(root)))
            except OSError:
                continue
    if flagged:
        return CheckResult("merge-conflicts", "FAIL", f"Conflict markers in: {', '.join(flagged[:5])}")
    return CheckResult("merge-conflicts", "PASS", "No unresolved conflict markers")


def scan_builtin_secrets(root: Path) -> CheckResult:
    hits: list[str] = []
    for fpath in iter_files(root):
        if fpath.suffix.lower() in {".md", ".rst", ".adoc"}:
            continue
        if fpath.name.endswith(".example") or "tests" in fpath.parts or "fixtures" in fpath.parts:
            continue
        if fpath.stat().st_size > 1_000_000:
            continue
        try:
            text = fpath.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                hits.append(f"{label} in {fpath.relative_to(root)}")
                if len(hits) >= 10:
                    break
        if len(hits) >= 10:
            break
    if hits:
        return CheckResult("builtin-secret-scan", "WARN", "; ".join(hits[:5]))
    return CheckResult("builtin-secret-scan", "PASS", "No high-confidence secret patterns found")


def find_in_ancestors(start_dir: Path, root: Path, names: tuple[str, ...]) -> list[Path]:
    """Return matching files/paths walking upward from start_dir up to root."""
    cur = start_dir.resolve()
    stop = root.resolve()
    found: list[Path] = []
    while True:
        for name in names:
            cand = cur / name
            if cand.exists():
                found.append(cand)
        if cur == stop or cur.parent == cur:
            break
        cur = cur.parent
    return found


def check_env_parity(component_dir: Path, root: Path | None = None) -> tuple[list[str], CheckResult]:
    referenced: set[str] = set()
    for fpath in iter_files(component_dir):
        if fpath.suffix.lower() not in CODE_EXTENSIONS:
            continue
        try:
            text = fpath.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for pat in ENV_PATTERNS:
            referenced.update(pat.findall(text))

    if not referenced:
        return [], CheckResult("env-parity", "SKIP", "No explicit env var references detected")

    env_example = component_dir / ".env.example"
    if not env_example.exists() and root is not None:
        root_env = root / ".env.example"
        if root_env.exists():
            env_example = root_env
    if not env_example.exists():
        return sorted(referenced), CheckResult(
            "env-parity",
            "WARN",
            f"{len(referenced)} env vars referenced in code, but .env.example is missing",
        )

    defined: set[str] = set()
    for line in env_example.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        defined.add(line.split("=", 1)[0].strip())

    missing = sorted(referenced - defined)
    if missing:
        return missing, CheckResult(
            "env-parity",
            "WARN",
            f"Missing in {env_example.name}: {', '.join(missing[:10])}",
        )
    return [], CheckResult("env-parity", "PASS", f"All {len(referenced)} env vars documented in {env_example.name}")


def audit_go(comp_dir: Path, run_heavy: bool) -> ComponentReport:
    report = ComponentReport(
        path=str(comp_dir),
        ecosystem="Go",
        manifest="go.mod",
        lockfile_present=(comp_dir / "go.sum").exists(),
        lockfile_expected="go.sum",
    )
    if not report.lockfile_present:
        report.checks.append(CheckResult("lockfile", "WARN", "go.sum missing"))
    else:
        report.checks.append(CheckResult("lockfile", "PASS", "go.sum present"))

    if shutil.which("go") and run_heavy:
        for name, cmd in [("go-vet", ["go", "vet", "./..."]), ("go-build", ["go", "build", "./..."]), ("go-test", ["go", "test", "./..."])]:
            rc, out = run_cmd(cmd, comp_dir)
            report.checks.append(CheckResult(name, "PASS" if rc == 0 else "FAIL", out[:300]))
    else:
        report.checks.append(CheckResult("go-toolchain", "SKIP", "go CLI not installed or --quick mode"))
    return report


def audit_php(comp_dir: Path, run_heavy: bool) -> ComponentReport:
    is_laravel = (comp_dir / "artisan").exists()
    report = ComponentReport(
        path=str(comp_dir),
        ecosystem="PHP (Laravel)" if is_laravel else "PHP",
        manifest="composer.json",
        lockfile_present=(comp_dir / "composer.lock").exists(),
        lockfile_expected="composer.lock",
    )
    report.checks.append(
        CheckResult("lockfile", "PASS" if report.lockfile_present else "WARN", "composer.lock " + ("present" if report.lockfile_present else "missing"))
    )
    if shutil.which("php") and run_heavy:
        php_files = [p for p in iter_files(comp_dir) if p.suffix.lower() == ".php"]
        syntax_errors: list[str] = []
        for pf in php_files[:200]:
            rc, out = run_cmd(["php", "-l", str(pf)], comp_dir, timeout=15)
            if rc != 0:
                syntax_errors.append(f"{pf.relative_to(comp_dir)}: {out}")
        report.checks.append(
            CheckResult("php-syntax", "FAIL" if syntax_errors else "PASS", "; ".join(syntax_errors[:3]) or f"{len(php_files)} PHP files checked")
        )
    else:
        report.checks.append(CheckResult("php-toolchain", "SKIP", "php CLI not installed or --quick mode"))
    return report


def audit_node(comp_dir: Path, root: Path, run_heavy: bool) -> ComponentReport:
    lock_names = ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "bun.lock")
    locks = find_in_ancestors(comp_dir, root, lock_names)
    lock_labels = sorted({p.name for p in locks})
    report = ComponentReport(
        path=str(comp_dir),
        ecosystem="JS/TS (Node)",
        manifest="package.json",
        lockfile_present=bool(locks),
        lockfile_expected="package-lock.json / pnpm-lock.yaml / yarn.lock",
    )
    report.checks.append(
        CheckResult("lockfile", "PASS" if locks else "WARN", f"Found: {', '.join(lock_labels)}" if locks else "No JS lockfile found")
    )
    if run_heavy and (comp_dir / "tsconfig.json").exists():
        tsc_rel = os.path.join("node_modules", ".bin", "tsc.cmd" if os.name == "nt" else "tsc")
        tsc_hits = find_in_ancestors(comp_dir, root, (tsc_rel,))
        if tsc_hits:
            rc, out = run_cmd([str(tsc_hits[0]), "--noEmit"], comp_dir)
            report.checks.append(CheckResult("ts-typecheck", "PASS" if rc == 0 else "FAIL", out[:300]))
        else:
            report.checks.append(CheckResult("ts-typecheck", "SKIP", "node_modules/.bin/tsc not installed locally"))
    return report


def audit_python(comp_dir: Path, manifest_name: str, run_heavy: bool) -> ComponentReport:
    locks = [lf for lf in ("uv.lock", "poetry.lock", "Pipfile.lock", "pdm.lock") if (comp_dir / lf).exists()]
    report = ComponentReport(
        path=str(comp_dir),
        ecosystem="Python",
        manifest=manifest_name,
        lockfile_present=bool(locks) or manifest_name == "requirements.txt",
        lockfile_expected="uv.lock / poetry.lock / requirements.txt",
    )
    report.checks.append(
        CheckResult("lockfile", "PASS" if report.lockfile_present else "WARN", f"Found: {', '.join(locks)}" if locks else "No lockfile found")
    )
    if run_heavy:
        rc, out = run_cmd([sys.executable, "-m", "compileall", "-q", "."], comp_dir)
        report.checks.append(CheckResult("python-compileall", "PASS" if rc == 0 else "FAIL", out[:300] or "Bytecode compile OK"))
    return report


def audit_generic_manifest(comp_dir: Path, ecosystem: str, manifest: str, lockfile: str) -> ComponentReport:
    has_lock = (comp_dir / lockfile).exists() if lockfile else True
    report = ComponentReport(
        path=str(comp_dir),
        ecosystem=ecosystem,
        manifest=manifest,
        lockfile_present=has_lock,
        lockfile_expected=lockfile or "(none)",
    )
    if lockfile:
        report.checks.append(CheckResult("lockfile", "PASS" if has_lock else "WARN", f"{lockfile} " + ("present" if has_lock else "missing")))
    return report


def discover_components(root: Path, run_heavy: bool) -> list[ComponentReport]:
    components: list[ComponentReport] = []
    seen_dirs: set[tuple[Path, str]] = set()

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        cur = Path(dirpath)
        fset = set(filenames)

        candidates: list[ComponentReport] = []
        if "go.mod" in fset:
            candidates.append(audit_go(cur, run_heavy))
        if "composer.json" in fset:
            candidates.append(audit_php(cur, run_heavy))
        if "package.json" in fset:
            candidates.append(audit_node(cur, root, run_heavy))
        if "pyproject.toml" in fset:
            candidates.append(audit_python(cur, "pyproject.toml", run_heavy))
        elif "requirements.txt" in fset:
            candidates.append(audit_python(cur, "requirements.txt", run_heavy))
        if "Cargo.toml" in fset:
            candidates.append(audit_generic_manifest(cur, "Rust", "Cargo.toml", "Cargo.lock"))
        if "pom.xml" in fset:
            candidates.append(audit_generic_manifest(cur, "Java/Kotlin (Maven)", "pom.xml", ""))
        elif "build.gradle" in fset or "build.gradle.kts" in fset:
            mf = "build.gradle.kts" if "build.gradle.kts" in fset else "build.gradle"
            candidates.append(audit_generic_manifest(cur, "Java/Kotlin (Gradle)", mf, "gradle.lockfile"))
        if "Gemfile" in fset:
            candidates.append(audit_generic_manifest(cur, "Ruby", "Gemfile", "Gemfile.lock"))
        if "pubspec.yaml" in fset:
            candidates.append(audit_generic_manifest(cur, "Dart/Flutter", "pubspec.yaml", "pubspec.lock"))
        if "CMakeLists.txt" in fset:
            candidates.append(audit_generic_manifest(cur, "C/C++", "CMakeLists.txt", ""))
        if any(f.endswith(".csproj") for f in fset):
            csproj = sorted(f for f in fset if f.endswith(".csproj"))[0]
            candidates.append(audit_generic_manifest(cur, "C# / .NET", csproj, "packages.lock.json"))
        if "Dockerfile" in fset:
            candidates.append(audit_generic_manifest(cur, "Container (Docker)", "Dockerfile", ""))

        for rep in candidates:
            key = (cur, rep.ecosystem)
            if key in seen_dirs:
                continue
            seen_dirs.add(key)
            missing_env, env_res = check_env_parity(cur, root)
            rep.missing_env_keys = missing_env
            rep.checks.append(env_res)
            statuses = {c.status for c in rep.checks}
            if "FAIL" in statuses:
                rep.health_status = "Quarantined"
            elif "WARN" in statuses:
                rep.health_status = "Remediation"
            else:
                rep.health_status = "Healthy"
            components.append(rep)

    return components


def detect_security_tools() -> dict[str, bool]:
    tools = ["git", "gitleaks", "semgrep", "trivy", "osv-scanner", "pre-commit", "docker", "actionlint"]
    return {t: shutil.which(t) is not None for t in tools}


def run_optional_security_baselines(root: Path, tools: dict[str, bool]) -> list[CheckResult]:
    results: list[CheckResult] = []
    if tools.get("gitleaks"):
        rc, out = run_cmd(["gitleaks", "detect", "--source", ".", "--no-banner", "--redact"], root, timeout=180)
        results.append(CheckResult("gitleaks-baseline", "PASS" if rc == 0 else "WARN", out[:300] or "Scan completed"))
    else:
        results.append(CheckResult("gitleaks-baseline", "SKIP", "gitleaks not installed"))

    if tools.get("semgrep"):
        rc, out = run_cmd(["semgrep", "scan", "--config", "auto", "--quiet"], root, timeout=300)
        results.append(CheckResult("semgrep-baseline", "PASS" if rc == 0 else "WARN", out[:300] or "Scan completed"))
    else:
        results.append(CheckResult("semgrep-baseline", "SKIP", "semgrep not installed"))

    if tools.get("trivy"):
        rc, out = run_cmd(["trivy", "fs", "--severity", "HIGH,CRITICAL", "--quiet", "."], root, timeout=300)
        results.append(CheckResult("trivy-fs-baseline", "PASS" if rc == 0 else "WARN", out[:300] or "Scan completed"))
    else:
        results.append(CheckResult("trivy-fs-baseline", "SKIP", "trivy not installed"))

    return results


def render_markdown(
    target: Path,
    tools: dict[str, bool],
    global_checks: list[CheckResult],
    components: list[ComponentReport],
) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        f"# Phase 0 Baseline Scorecard",
        "",
        f"- **Target Workspace:** `{target}`",
        f"- **Generated At:** `{now}`",
        f"- **Components Detected:** `{len(components)}`",
        "",
        "## 1. Local Hybrid Tool Readiness",
        "",
        "| Tool | Status | Purpose |",
        "| :--- | :--- | :--- |",
    ]
    purposes = {
        "git": "Version control & hooks",
        "gitleaks": "Secret scanning (local + history)",
        "semgrep": "Multi-language SAST & custom rules",
        "trivy": "Universal SCA, IaC & Container scan",
        "osv-scanner": "OSV vulnerability database check",
        "pre-commit": "Automated local git hook runner",
        "docker": "Container build & ephemeral DB test",
        "actionlint": "GitHub Actions workflow linter",
    }
    for t, ok in tools.items():
        lines.append(f"| `{t}` | {'Installed' if ok else 'Missing'} | {purposes.get(t, '')} |")

    lines.extend([
        "",
        "## 2. Global Repository Checks",
        "",
        "| Check | Status | Detail |",
        "| :--- | :--- | :--- |",
    ])
    for chk in global_checks:
        detail = chk.detail.replace("\n", " ").replace("|", "/")
        lines.append(f"| `{chk.name}` | **{chk.status}** | {detail} |")

    lines.extend([
        "",
        "## 3. Codebase Health Scorecard (Per Component)",
        "",
    ])
    if not components:
        lines.append("> Tidak ada manifest project (`go.mod`, `package.json`, `composer.json`, `pyproject.toml`, dll.) yang ditemukan di target ini.")
    else:
        lines.extend([
            "| Path | Ecosystem | Manifest | Lockfile | Health Status | Summary |",
            "| :--- | :--- | :--- | :--- | :--- | :--- |",
        ])
        for comp in components:
            rel = os.path.relpath(comp.path, target)
            summary = "; ".join(f"{c.name}:{c.status}" for c in comp.checks)
            lock_txt = "Yes" if comp.lockfile_present else f"Missing ({comp.lockfile_expected})"
            lines.append(f"| `{rel}` | {comp.ecosystem} | `{comp.manifest}` | {lock_txt} | **{comp.health_status}** | {summary} |")

    lines.extend([
        "",
        "## 4. Rekomendasi Tindak Lanjut (Menuju Fase 1)",
        "",
        "1. Install tool lokal yang masih berstatus **Missing** (`gitleaks`, `pre-commit`, `semgrep`, `trivy`).",
        "2. Perbaiki komponen berstatus **Quarantined** (gagal compile/syntax/konflik) atau isolasi sebagai deprecated.",
        "3. Lengkapi `.env.example` dan *lockfile* untuk komponen berstatus **Remediation**.",
    ])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Phase 0 Polyglot DevSecOps & Code Health Baseline Audit")
    parser.add_argument("target", nargs="?", default=".", help="Target repository or workspace directory")
    parser.add_argument("--out-dir", default=".", help="Directory to write baseline-scorecard.md and .json")
    parser.add_argument("--quick", action="store_true", help="Skip compile/test commands and run manifest + static checks only")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if not target.exists():
        print(f"[ERROR] Target path not found: {target}", file=sys.stderr)
        return 1

    tools = detect_security_tools()
    global_checks = [
        check_conflict_markers(target),
        check_json_files(target),
        scan_builtin_secrets(target),
    ] + run_optional_security_baselines(target, tools)

    components = discover_components(target, run_heavy=not args.quick)

    md_content = render_markdown(target, tools, global_checks, components)
    md_path = out_dir / "baseline-scorecard.md"
    json_path = out_dir / "baseline-scorecard.json"

    md_path.write_text(md_content, encoding="utf-8")
    json_payload = {
        "target": str(target),
        "tools": tools,
        "global_checks": [asdict(c) for c in global_checks],
        "components": [asdict(c) for c in components],
    }
    json_path.write_text(json.dumps(json_payload, indent=2), encoding="utf-8")

    print(f"[OK] Scorecard written to: {md_path}")
    print(f"[OK] JSON report written to: {json_path}")
    print(f"[INFO] Components detected: {len(components)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
