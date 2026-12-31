#!/usr/bin/env python3
"""
Fase 7 CLI Advisor (Non-Desktop / CI Runner).

Generates an Offline Remediation Playbook for any repository, and optionally enriches top findings
with BYOK AI suggestions when --ai is passed and GEMINI_API_KEY / OPENAI_API_KEY / Ollama is set.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import phase0_audit  # noqa: E402
import remediation_engine  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="SecureCode Remediation Playbook & Optional AI Advisor (CLI)")
    parser.add_argument("target", nargs="?", default=".", help="Target repository directory")
    parser.add_argument("--out", default="remediation-playbook.md", help="Output Markdown playbook path")
    parser.add_argument("--ai", action="store_true", help="Enable optional AI advice if API key / Ollama is configured")
    parser.add_argument("--quick", action="store_true", help="Skip heavy compile checks during scan")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    tools = phase0_audit.detect_security_tools()
    global_checks = [
        phase0_audit.check_conflict_markers(target),
        phase0_audit.check_json_files(target),
        phase0_audit.scan_builtin_secrets(target),
    ] + phase0_audit.run_optional_security_baselines(target, tools)
    components = phase0_audit.discover_components(target, run_heavy=not args.quick)

    findings = remediation_engine.build_offline_findings(target, tools, global_checks, components)
    cfg = remediation_engine.load_ai_config()

    lines = [
        "# SecureCode Remediation Playbook",
        "",
        f"- **Target:** `{target}`",
        f"- **Findings Count:** `{len(findings)}`",
        f"- **AI Mode:** `{cfg.provider if (args.ai and cfg.provider != 'none') else 'offline-only'}`",
        "",
    ]

    if not findings:
        lines.append("Tidak ada temuan yang perlu diperbaiki. Codebase sehat dan siap!")
    else:
        for idx, item in enumerate(findings, start=1):
            lines.extend([
                f"## {idx}. [{item.severity}] {item.title}",
                f"- **Kategori:** `{item.category}`",
                f"- **Path:** `{item.target_path}`",
                f"- **Detail:** {remediation_engine.redact_secrets(item.detail)}",
                "- **Langkah Solusi (Offline):**",
            ])
            for step in item.offline_steps:
                lines.append(f"  - {step}")

            if args.ai and cfg.provider != "none" and item.severity in {"HIGH", "WARN"}:
                try:
                    ai_res = remediation_engine.request_ai_remediation(cfg, item)
                    lines.append("- **Saran AI (BYOK):**")
                    if ai_res.get("explanation"):
                        lines.append(f"  - {ai_res['explanation']}")
                    if ai_res.get("steps"):
                        lines.append(ai_res["steps"])
                except Exception as exc:
                    lines.append(f"- **Saran AI:** Dilewati ({exc})")
            lines.append("")

    out_path = Path(args.out).resolve()
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[OK] Remediation playbook written to: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
