#!/usr/bin/env python3
"""
SecureCode Desktop GUI (Tkinter) — Phase 0-7 Hybrid DevSecOps, Code Health & Remediation Desktop.
Includes Offline Playbook + 1-Click Safe Fix + Optional BYOK AI Advisor (Gemini / Ollama / OpenAI-compatible).
"""

from __future__ import annotations

import json
import os
import sys
import threading
import tkinter as tk
from dataclasses import asdict
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import phase0_audit  # noqa: E402
import remediation_engine  # noqa: E402


def get_templates_root() -> Path:
    if hasattr(sys, "_MEIPASS"):
        bundled = Path(getattr(sys, "_MEIPASS")) / "templates"
        if bundled.exists():
            return bundled
    return SCRIPT_DIR.parent / "templates"


class SecureCodeApp:
    """Tkinter desktop GUI for Polyglot Security Scan, Code Health, and Remediation."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("SecureCode — Polyglot DevSecOps & Code Health Desktop (V2)")
        self.root.geometry("1080x740")
        self.root.minsize(900, 620)

        default_dir = Path.cwd()
        if default_dir.name.lower() == "dist" and (default_dir.parent / "scripts").exists():
            default_dir = default_dir.parent

        self.target_var = tk.StringVar(value=str(default_dir))
        self.out_var = tk.StringVar(value=str(default_dir))
        self.quick_var = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar(value="Siap. Pilih folder repo/proyek lalu klik Run Audit.")
        self.ai_badge_var = tk.StringVar()

        self.ai_cfg = remediation_engine.load_ai_config()
        self.last_md_path: Path | None = None
        self.last_components: list[phase0_audit.ComponentReport] = []
        self.last_findings: list[remediation_engine.FindingItem] = []
        self.pending_patch: dict[str, str] = {}
        self.selected_finding: remediation_engine.FindingItem | None = None

        self._build_ui()
        self._refresh_ai_badge()

    def _build_ui(self) -> None:
        style = ttk.Style()
        if "vista" in style.theme_names():
            style.theme_use("vista")
        elif "clam" in style.theme_names():
            style.theme_use("clam")

        main = ttk.Frame(self.root, padding=14)
        main.pack(fill=tk.BOTH, expand=True)

        top_bar = ttk.Frame(main)
        top_bar.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(
            top_bar,
            text="SecureCode Desktop — Scanner, Code Health & Remediation Assistant",
            font=("Segoe UI", 13, "bold"),
        ).pack(side=tk.LEFT)

        quick_nav = ttk.Frame(top_bar)
        quick_nav.pack(side=tk.RIGHT)
        ttk.Button(quick_nav, text="Atur AI / API Key", command=lambda: self.tabs.select(4)).pack(side=tk.RIGHT, padx=(6, 0))
        ttk.Button(quick_nav, text="Menu Perbaikan", command=lambda: self.tabs.select(2)).pack(side=tk.RIGHT, padx=(6, 0))
        ttk.Button(quick_nav, text="Laporan", command=lambda: self.tabs.select(3)).pack(side=tk.RIGHT, padx=(6, 0))
        badge_lbl = ttk.Label(quick_nav, textvariable=self.ai_badge_var, font=("Segoe UI", 9, "bold"), foreground="#1d4ed8", cursor="hand2")
        badge_lbl.pack(side=tk.RIGHT, padx=(0, 8))
        badge_lbl.bind("<Button-1>", lambda _e: self.tabs.select(4))

        # Path selectors
        form = ttk.LabelFrame(main, text="Target & Pengaturan Audit", padding=10)
        form.pack(fill=tk.X, pady=(0, 8))
        form.columnconfigure(1, weight=1)

        ttk.Label(form, text="Folder Repo / Proyek:").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(form, textvariable=self.target_var).grid(row=0, column=1, sticky="ew", pady=4)
        ttk.Button(form, text="Browse...", command=self._pick_target).grid(row=0, column=2, padx=(8, 0), pady=4)

        ttk.Label(form, text="Folder Output Laporan:").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(form, textvariable=self.out_var).grid(row=1, column=1, sticky="ew", pady=4)
        ttk.Button(form, text="Browse...", command=self._pick_output).grid(row=1, column=2, padx=(8, 0), pady=4)

        opts = ttk.Frame(form)
        opts.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(6, 0))
        ttk.Checkbutton(
            opts,
            text="Quick Mode (lewati compile/test berat, cek manifest, env-parity, & secret cepat)",
            variable=self.quick_var,
        ).pack(side=tk.LEFT)

        btns = ttk.Frame(opts)
        btns.pack(side=tk.RIGHT)
        self.open_btn = ttk.Button(btns, text="Buka Scorecard (.md)", command=self._open_report, state=tk.DISABLED)
        self.open_btn.pack(side=tk.RIGHT, padx=(8, 0))
        self.run_btn = ttk.Button(btns, text="Run Audit", command=self._start_audit)
        self.run_btn.pack(side=tk.RIGHT)

        # Summary strip
        summary = ttk.Frame(main)
        summary.pack(fill=tk.X, pady=(0, 8))
        self.lbl_total = ttk.Label(summary, text="Komponen: -", font=("Segoe UI", 9, "bold"))
        self.lbl_total.pack(side=tk.LEFT, padx=(0, 16))
        self.lbl_healthy = ttk.Label(summary, text="Healthy: -", foreground="#15803d", font=("Segoe UI", 9, "bold"))
        self.lbl_healthy.pack(side=tk.LEFT, padx=(0, 16))
        self.lbl_remediation = ttk.Label(summary, text="Remediation: -", foreground="#b45309", font=("Segoe UI", 9, "bold"))
        self.lbl_remediation.pack(side=tk.LEFT, padx=(0, 16))
        self.lbl_quarantined = ttk.Label(summary, text="Quarantined: -", foreground="#b91c1c", font=("Segoe UI", 9, "bold"))
        self.lbl_quarantined.pack(side=tk.LEFT, padx=(0, 16))
        self.lbl_findings = ttk.Label(summary, text="Temuan Solusi: -", foreground="#7c3aed", font=("Segoe UI", 9, "bold"))
        self.lbl_findings.pack(side=tk.LEFT)

        # Notebook tabs
        self.tabs = ttk.Notebook(main)
        self.tabs.pack(fill=tk.BOTH, expand=True)

        self._build_scorecard_tab()
        self._build_global_tab()
        self._build_remediation_tab()
        self._build_markdown_tab()
        self._build_settings_tab()

        # Status bar
        status_bar = ttk.Frame(main)
        status_bar.pack(fill=tk.X, pady=(8, 0))
        ttk.Label(status_bar, textvariable=self.status_var).pack(side=tk.LEFT)
        self.progress = ttk.Progressbar(status_bar, mode="indeterminate", length=180)
        self.progress.pack(side=tk.RIGHT)

    def _build_scorecard_tab(self) -> None:
        tab_comp = ttk.Frame(self.tabs, padding=6)
        self.tabs.add(tab_comp, text="Codebase Health Scorecard")
        cols = ("path", "ecosystem", "manifest", "lockfile", "health", "summary")
        self.comp_tree = ttk.Treeview(tab_comp, columns=cols, show="headings")
        headers = {
            "path": ("Path", 180),
            "ecosystem": ("Bahasa / Stack", 120),
            "manifest": ("Manifest", 110),
            "lockfile": ("Lockfile", 130),
            "health": ("Status", 100),
            "summary": ("Ringkasan Cek", 320),
        }
        for col, (title, width) in headers.items():
            self.comp_tree.heading(col, text=title)
            self.comp_tree.column(col, width=width, anchor="w")
        self.comp_tree.tag_configure("Healthy", foreground="#15803d")
        self.comp_tree.tag_configure("Remediation", foreground="#b45309")
        self.comp_tree.tag_configure("Quarantined", foreground="#b91c1c")

        tree_scroll = ttk.Scrollbar(tab_comp, orient=tk.VERTICAL, command=self.comp_tree.yview)
        self.comp_tree.configure(yscrollcommand=tree_scroll.set)
        self.comp_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)

    def _build_global_tab(self) -> None:
        tab_global = ttk.Frame(self.tabs, padding=6)
        self.tabs.add(tab_global, text="Global Checks & Tools")
        self.global_tree = ttk.Treeview(tab_global, columns=("category", "name", "status", "detail"), show="headings")
        for col, title, w in [
            ("category", "Kategori", 120),
            ("name", "Item / Tool", 180),
            ("status", "Status", 100),
            ("detail", "Detail", 520),
        ]:
            self.global_tree.heading(col, text=title)
            self.global_tree.column(col, width=w, anchor="w")
        g_scroll = ttk.Scrollbar(tab_global, orient=tk.VERTICAL, command=self.global_tree.yview)
        self.global_tree.configure(yscrollcommand=g_scroll.set)
        self.global_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        g_scroll.pack(side=tk.RIGHT, fill=tk.Y)

    def _build_remediation_tab(self) -> None:
        tab_rem = ttk.Frame(self.tabs, padding=6)
        self.tabs.add(tab_rem, text="Solusi & AI Fix")

        # Quick safe action bar (Offline, no API key needed)
        action_bar = ttk.LabelFrame(tab_rem, text="1-Click Safe Fix (Offline — Tanpa API Key)", padding=6)
        action_bar.pack(fill=tk.X, pady=(0, 6))
        ttk.Button(action_bar, text="Sync .env.example", command=self._action_sync_env).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(action_bar, text="Pasang Guardrails Hybrid", command=self._action_install_guardrails).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(action_bar, text="Jalankan Package Audit Fix", command=self._action_package_fix).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(action_bar, text="Rollback Backup Terakhir", command=self._action_rollback).pack(side=tk.RIGHT)

        paned = ttk.PanedWindow(tab_rem, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(paned, padding=(0, 0, 6, 0))
        paned.add(left, weight=1)
        self.find_tree = ttk.Treeview(left, columns=("sev", "title"), show="headings")
        self.find_tree.heading("sev", text="Level")
        self.find_tree.column("sev", width=65, anchor="w")
        self.find_tree.heading("title", text="Temuan / Masalah")
        self.find_tree.column("title", width=270, anchor="w")
        self.find_tree.bind("<<TreeviewSelect>>", self._on_finding_select)
        f_scroll = ttk.Scrollbar(left, orient=tk.VERTICAL, command=self.find_tree.yview)
        self.find_tree.configure(yscrollcommand=f_scroll.set)
        self.find_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        f_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        right = ttk.Frame(paned, padding=(6, 0, 0, 0))
        paned.add(right, weight=2)

        ai_ctrl = ttk.Frame(right)
        ai_ctrl.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(ai_ctrl, text="File Konteks (Opsional):").pack(side=tk.LEFT)
        self.ctx_file_var = tk.StringVar()
        ttk.Entry(ai_ctrl, textvariable=self.ctx_file_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6)
        ttk.Button(ai_ctrl, text="Pilih File...", command=self._pick_ctx_file).pack(side=tk.LEFT, padx=(0, 6))
        self.ai_ask_btn = ttk.Button(ai_ctrl, text="Analisis Solusi AI (BYOK)", command=self._ask_ai)
        self.ai_ask_btn.pack(side=tk.LEFT, padx=(0, 6))
        self.apply_patch_btn = ttk.Button(ai_ctrl, text="Terapkan Patch & Verifikasi", command=self._apply_ai_patch, state=tk.DISABLED)
        self.apply_patch_btn.pack(side=tk.LEFT)

        self.sol_text = scrolledtext.ScrolledText(right, wrap=tk.WORD, font=("Consolas", 9))
        self.sol_text.pack(fill=tk.BOTH, expand=True)

    def _build_markdown_tab(self) -> None:
        tab_md = ttk.Frame(self.tabs, padding=6)
        self.tabs.add(tab_md, text="Laporan Markdown")
        self.md_text = scrolledtext.ScrolledText(tab_md, wrap=tk.WORD, font=("Consolas", 9))
        self.md_text.pack(fill=tk.BOTH, expand=True)

    def _build_settings_tab(self) -> None:
        tab_set = ttk.Frame(self.tabs, padding=14)
        self.tabs.add(tab_set, text="Pengaturan AI (Opsional)")

        box = ttk.LabelFrame(tab_set, text="Mode Asisten Solusi (BYOK — Tersimpan Lokal di %APPDATA%\\SecureCode)", padding=12)
        box.pack(fill=tk.X)
        box.columnconfigure(1, weight=1)

        self.prov_var = tk.StringVar(value=self.ai_cfg.provider)
        self.key_var = tk.StringVar(value=self.ai_cfg.api_key)
        self.model_var = tk.StringVar(value=self.ai_cfg.model)
        self.url_var = tk.StringVar(value=self.ai_cfg.base_url)

        ttk.Label(box, text="Mode Provider:").grid(row=0, column=0, sticky="w", padx=(0, 10), pady=6)
        prov_combo = ttk.Combobox(
            box,
            textvariable=self.prov_var,
            values=["none", "gemini", "ollama", "openai_compatible"],
            state="readonly",
        )
        prov_combo.grid(row=0, column=1, sticky="w", pady=6)

        ttk.Label(box, text="API Key (Opsional):").grid(row=1, column=0, sticky="w", padx=(0, 10), pady=6)
        key_row = ttk.Frame(box)
        key_row.grid(row=1, column=1, sticky="ew", pady=6)
        key_row.columnconfigure(0, weight=1)
        self.show_key_var = tk.BooleanVar(value=False)
        self.key_entry = ttk.Entry(key_row, textvariable=self.key_var, show="*")
        self.key_entry.grid(row=0, column=0, sticky="ew")
        ttk.Checkbutton(key_row, text="Tampilkan", variable=self.show_key_var, command=self._toggle_key_visibility).grid(row=0, column=1, padx=(6, 0))
        ttk.Button(key_row, text="Paste", command=self._paste_api_key).grid(row=0, column=2, padx=(6, 0))

        ttk.Label(box, text="Model AI:").grid(row=2, column=0, sticky="w", padx=(0, 10), pady=6)
        ttk.Entry(box, textvariable=self.model_var).grid(row=2, column=1, sticky="ew", pady=6)

        ttk.Label(box, text="Base URL (Ollama / OpenAI):").grid(row=3, column=0, sticky="w", padx=(0, 10), pady=6)
        ttk.Entry(box, textvariable=self.url_var).grid(row=3, column=1, sticky="ew", pady=6)

        act = ttk.Frame(box)
        act.grid(row=4, column=0, columnspan=2, sticky="w", pady=(10, 0))
        ttk.Button(act, text="Simpan Pengaturan", command=self._save_ai_settings).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(act, text="Test Koneksi AI", command=self._test_ai_conn).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(act, text="Pakai Mode Offline (Tanpa Key)", command=self._reset_offline).pack(side=tk.LEFT)

        note = (
            "Catatan Keamanan:\n"
            "• API Key Anda tidak pernah disimpan di dalam folder repo Git.\n"
            "• Mode 'none' tetap mendukung Playbook Solusi Offline & 1-Click Safe Fix tanpa biaya API.\n"
            "• Sebelum mengirim cuplikan kode ke AI eksternal, Secret Redaction Guard otomatis menyensor token/password.\n"
            "• Pilih 'ollama' (http://localhost:11434/v1) jika ingin memakai model AI lokal gratis 100% offline."
        )
        ttk.Label(tab_set, text=note, justify="left", padding=(4, 12)).pack(anchor="w")

    def _refresh_ai_badge(self) -> None:
        if self.ai_cfg.provider == "none":
            self.ai_badge_var.set("Mode: Offline Playbook (Tanpa API Key)")
        elif self.ai_cfg.provider == "ollama":
            self.ai_badge_var.set(f"Mode: Ollama Lokal ({self.ai_cfg.model})")
        else:
            has_key = "Key OK" if self.ai_cfg.api_key else "Key Kosong"
            self.ai_badge_var.set(f"Mode: {self.ai_cfg.provider} ({has_key})")

    def _save_ai_settings(self) -> None:
        self.ai_cfg = remediation_engine.AIConfig(
            provider=self.prov_var.get().strip(),
            api_key=self.key_var.get().strip(),
            model=self.model_var.get().strip() or "gemini-2.5-flash",
            base_url=self.url_var.get().strip() or "http://localhost:11434/v1",
        )
        path = remediation_engine.save_ai_config(self.ai_cfg)
        self._refresh_ai_badge()
        messagebox.showinfo("Pengaturan Disimpan", f"Konfigurasi tersimpan aman di:\n{path}")

    def _reset_offline(self) -> None:
        self.prov_var.set("none")
        self.key_var.set("")
        self._save_ai_settings()

    def _toggle_key_visibility(self) -> None:
        self.key_entry.configure(show="" if self.show_key_var.get() else "*")

    def _paste_api_key(self) -> None:
        try:
            clip = self.root.clipboard_get().strip()
            if clip:
                self.key_var.set(clip)
        except Exception:
            messagebox.showwarning("Clipboard Kosong", "Tidak ada teks API key di clipboard.")

    def _test_ai_conn(self) -> None:
        cfg = remediation_engine.AIConfig(
            provider=self.prov_var.get().strip(),
            api_key=self.key_var.get().strip(),
            model=self.model_var.get().strip() or "gemini-2.5-flash",
            base_url=self.url_var.get().strip() or "http://localhost:11434/v1",
        )
        ok, msg = remediation_engine.test_ai_connection(cfg)
        if ok:
            messagebox.showinfo("Test Koneksi AI", msg)
        else:
            messagebox.showerror("Test Koneksi AI", msg)

    def _pick_target(self) -> None:
        chosen = filedialog.askdirectory(initialdir=self.target_var.get() or ".")
        if chosen:
            self.target_var.set(chosen)
            self.out_var.set(chosen)

    def _pick_output(self) -> None:
        chosen = filedialog.askdirectory(initialdir=self.out_var.get() or ".")
        if chosen:
            self.out_var.set(chosen)

    def _pick_ctx_file(self) -> None:
        chosen = filedialog.askopenfilename(initialdir=self.target_var.get() or ".")
        if chosen:
            self.ctx_file_var.set(chosen)

    def _open_report(self) -> None:
        if self.last_md_path and self.last_md_path.exists() and os.name == "nt":
            os.startfile(str(self.last_md_path))

    def _start_audit(self) -> None:
        target = Path(self.target_var.get()).resolve()
        out_dir = Path(self.out_var.get()).resolve()
        if not target.exists() or not target.is_dir():
            messagebox.showerror("Folder Tidak Valid", f"Folder target tidak ditemukan:\n{target}")
            return

        self.run_btn.configure(state=tk.DISABLED)
        self.open_btn.configure(state=tk.DISABLED)
        self.progress.start(10)
        self.status_var.set(f"Memindai {target} ...")

        threading.Thread(target=self._run_worker, args=(target, out_dir, self.quick_var.get()), daemon=True).start()

    def _run_worker(self, target: Path, out_dir: Path, quick: bool) -> None:
        try:
            out_dir.mkdir(parents=True, exist_ok=True)
            tools = phase0_audit.detect_security_tools()
            global_checks = [
                phase0_audit.check_conflict_markers(target),
                phase0_audit.check_json_files(target),
                phase0_audit.scan_builtin_secrets(target),
            ] + phase0_audit.run_optional_security_baselines(target, tools)
            components = phase0_audit.discover_components(target, run_heavy=not quick)
            findings = remediation_engine.build_offline_findings(target, tools, global_checks, components)

            md_content = phase0_audit.render_markdown(target, tools, global_checks, components)
            md_path = out_dir / "baseline-scorecard.md"
            json_path = out_dir / "baseline-scorecard.json"
            md_path.write_text(md_content, encoding="utf-8")
            json_path.write_text(
                json.dumps(
                    {
                        "target": str(target),
                        "tools": tools,
                        "global_checks": [asdict(c) for c in global_checks],
                        "components": [asdict(c) for c in components],
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )
            self.root.after(0, self._on_complete, target, tools, global_checks, components, findings, md_content, md_path)
        except Exception as exc:
            self.root.after(0, self._on_error, str(exc))

    def _on_complete(
        self,
        target: Path,
        tools: dict[str, bool],
        global_checks: list[phase0_audit.CheckResult],
        components: list[phase0_audit.ComponentReport],
        findings: list[remediation_engine.FindingItem],
        md_content: str,
        md_path: Path,
    ) -> None:
        self.progress.stop()
        self.run_btn.configure(state=tk.NORMAL)
        self.last_md_path = md_path
        self.last_components = components
        self.last_findings = findings
        self.open_btn.configure(state=tk.NORMAL)

        for tree in (self.comp_tree, self.global_tree, self.find_tree):
            for item in tree.get_children():
                tree.delete(item)

        healthy = sum(1 for c in components if c.health_status == "Healthy")
        remediation = sum(1 for c in components if c.health_status == "Remediation")
        quarantined = sum(1 for c in components if c.health_status == "Quarantined")

        self.lbl_total.configure(text=f"Komponen: {len(components)}")
        self.lbl_healthy.configure(text=f"Healthy: {healthy}")
        self.lbl_remediation.configure(text=f"Remediation: {remediation}")
        self.lbl_quarantined.configure(text=f"Quarantined: {quarantined}")
        self.lbl_findings.configure(text=f"Temuan Solusi: {len(findings)}")

        for comp in components:
            rel = os.path.relpath(comp.path, target)
            lock_txt = "Yes" if comp.lockfile_present else f"Missing ({comp.lockfile_expected})"
            summary_txt = "; ".join(f"{c.name}:{c.status}" for c in comp.checks)
            self.comp_tree.insert("", tk.END, values=(rel, comp.ecosystem, comp.manifest, lock_txt, comp.health_status, summary_txt), tags=(comp.health_status,))

        for chk in global_checks:
            self.global_tree.insert("", tk.END, values=("Global Check", chk.name, chk.status, chk.detail))
        for tool_name, installed in tools.items():
            self.global_tree.insert(
                "",
                tk.END,
                values=("Local CLI", tool_name, "Installed" if installed else "Missing", "Tersedia di PATH" if installed else "Opsional — install untuk scan penuh"),
            )

        for idx, f in enumerate(findings):
            self.find_tree.insert("", tk.END, iid=str(idx), values=(f.severity, f.title))

        self.md_text.delete("1.0", tk.END)
        self.md_text.insert("1.0", md_content)
        self.sol_text.delete("1.0", tk.END)
        if not findings:
            self.sol_text.insert("1.0", "Tidak ada temuan! Seluruh modul sehat dan bersih.")
        else:
            self.sol_text.insert("1.0", "Pilih salah satu temuan di sebelah kiri untuk melihat catatan solusi offline atau analisis AI.")
        self.status_var.set(f"Selesai! {len(components)} komponen dipindai, {len(findings)} saran perbaikan tersedia.")

    def _on_error(self, err_msg: str) -> None:
        self.progress.stop()
        self.run_btn.configure(state=tk.NORMAL)
        self.status_var.set("Audit gagal.")
        messagebox.showerror("Error Audit", err_msg)

    def _on_finding_select(self, _event: object) -> None:
        sel = self.find_tree.selection()
        if not sel:
            return
        idx = int(sel[0])
        if idx < 0 or idx >= len(self.last_findings):
            return
        item = self.last_findings[idx]
        self.selected_finding = item
        self.pending_patch = {}
        self.apply_patch_btn.configure(state=tk.DISABLED)

        lines = [
            f"=== [{item.severity}] {item.title} ===",
            f"Kategori : {item.category}",
            f"Path     : {item.target_path}",
            "",
            "Detail Temuan:",
            item.detail,
            "",
            "Catatan Solusi (Mode Offline — Tanpa API Key):",
        ]
        for s in item.offline_steps:
            lines.append(f"  • {s}")
        self.sol_text.delete("1.0", tk.END)
        self.sol_text.insert("1.0", "\n".join(lines))

    def _action_sync_env(self) -> None:
        target = Path(self.target_var.get()).resolve()
        if not self.last_components:
            messagebox.showinfo("Info", "Jalankan Run Audit terlebih dahulu.")
            return
        if not messagebox.askyesno("Konfirmasi Sync .env.example", f"Tambahkan variabel env yang kurang ke {target / '.env.example'}? (Backup otomatis dibuat)."):
            return
        ok, msg = remediation_engine.sync_env_example(target, self.last_components)
        messagebox.showinfo("Sync .env.example" if ok else "Gagal", msg)
        if ok:
            self._start_audit()

    def _action_install_guardrails(self) -> None:
        target = Path(self.target_var.get()).resolve()
        templates_root = get_templates_root()
        if not messagebox.askyesno("Pasang Guardrails Hybrid", f"Salin file template Fase 1-6 (yang belum ada) ke:\n{target}?"):
            return
        ok, msg = remediation_engine.install_hybrid_guardrails(target, templates_root)
        messagebox.showinfo("Pasang Guardrails" if ok else "Gagal", msg)
        if ok:
            self._start_audit()

    def _action_package_fix(self) -> None:
        target = Path(self.target_var.get()).resolve()
        if not messagebox.askyesno("Konfirmasi Package Audit Fix", f"Jalankan npm audit fix / go mod tidy (non-breaking) di:\n{target}?"):
            return
        self.status_var.set("Menjalankan package audit fix ...")
        self.progress.start(10)

        def worker() -> None:
            ok, msg = remediation_engine.run_safe_audit_fix(target)
            self.root.after(0, self._on_pkg_fix_done, ok, msg)

        threading.Thread(target=worker, daemon=True).start()

    def _on_pkg_fix_done(self, ok: bool, msg: str) -> None:
        self.progress.stop()
        self.status_var.set("Selesai.")
        messagebox.showinfo("Package Audit Fix" if ok else "Peringatan", msg)

    def _action_rollback(self) -> None:
        if not messagebox.askyesno("Konfirmasi Rollback", "Kembalikan file terakhir dari backup snapshot?"):
            return
        ok, msg = remediation_engine.restore_last_snapshot()
        messagebox.showinfo("Rollback" if ok else "Gagal", msg)

    def _ask_ai(self) -> None:
        if not self.selected_finding:
            messagebox.showinfo("Info", "Pilih salah satu temuan di daftar kiri terlebih dahulu.")
            return
        if self.ai_cfg.provider == "none":
            messagebox.showinfo(
                "Mode Offline Aktif",
                "API Key belum diset (Mode Offline).\nAnda tetap bisa memakai Catatan Solusi Offline & 1-Click Fix, atau isi API Key / pilih Ollama di tab 'Pengaturan AI (Opsional)'.",
            )
            return

        ctx = Path(self.ctx_file_var.get()).resolve() if self.ctx_file_var.get().strip() else None
        self.ai_ask_btn.configure(state=tk.DISABLED)
        self.progress.start(10)
        self.status_var.set(f"Meminta analisis solusi dari {self.ai_cfg.provider} (Secret Redaction aktif) ...")

        def worker() -> None:
            try:
                res = remediation_engine.request_ai_remediation(self.ai_cfg, self.selected_finding, ctx)
                self.root.after(0, self._on_ai_done, res, None)
            except Exception as exc:
                self.root.after(0, self._on_ai_done, None, str(exc))

        threading.Thread(target=worker, daemon=True).start()

    def _on_ai_done(self, res: dict[str, str] | None, err: str | None) -> None:
        self.progress.stop()
        self.ai_ask_btn.configure(state=tk.NORMAL)
        self.status_var.set("Selesai.")
        if err or res is None:
            messagebox.showerror("AI Remediation Error", err or "Respons tidak valid.")
            return

        self.sol_text.insert(tk.END, "\n\n================ SARAN SOLUSI AI (BYOK) ================\n")
        if res.get("explanation"):
            self.sol_text.insert(tk.END, f"\nPenjelasan:\n{res['explanation']}\n")
        if res.get("steps"):
            self.sol_text.insert(tk.END, f"\nLangkah Perbaikan:\n{res['steps']}\n")
        if res.get("diff"):
            self.sol_text.insert(tk.END, f"\nPreview Patch (Unified Diff):\n{res['diff']}\n")
            self.pending_patch = res
            self.apply_patch_btn.configure(state=tk.NORMAL)
        else:
            self.pending_patch = {}
            self.apply_patch_btn.configure(state=tk.DISABLED)

    def _apply_ai_patch(self) -> None:
        ctx_str = self.ctx_file_var.get().strip()
        if not ctx_str or not self.pending_patch.get("old_code"):
            return
        ctx_path = Path(ctx_str).resolve()
        target_root = Path(self.target_var.get()).resolve()
        if not messagebox.askyesno("Konfirmasi Terapkan Patch", f"Terapkan patch ke file berikut dan verifikasi ulang?\n{ctx_path}"):
            return
        ok, msg = remediation_engine.apply_patch_and_verify(
            ctx_path,
            self.pending_patch["old_code"],
            self.pending_patch["new_code"],
            target_root,
        )
        if ok and self.selected_finding:
            remediation_engine.save_knowledge_entry(self.selected_finding.id, self.pending_patch.get("explanation", "AI patch applied"))
        messagebox.showinfo("Verifikasi Patch" if ok else "Peringatan", msg)
        self.apply_patch_btn.configure(state=tk.DISABLED)


def main() -> int:
    root = tk.Tk()
    SecureCodeApp(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
