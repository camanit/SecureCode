#!/usr/bin/env python3
"""
SecureCode Desktop GUI (Tkinter) — Bilingual (ID / EN) Phase 0-7 Hybrid DevSecOps & Remediation Desktop.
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

TRANSLATIONS: dict[str, dict[str, str]] = {
    "id": {
        "win_title": "SecureCode — Polyglot DevSecOps & Code Health Desktop (V2)",
        "app_header": "SecureCode Desktop — Scanner, Code Health & Remediation Assistant",
        "btn_report": "Laporan",
        "btn_remediation": "Menu Perbaikan",
        "btn_ai_settings": "Atur AI / API Key",
        "grp_target": "Target & Pengaturan Audit",
        "lbl_repo": "Folder Repo / Proyek:",
        "lbl_out": "Folder Output Laporan:",
        "btn_browse": "Browse...",
        "chk_quick": "Quick Mode (lewati compile/test berat, cek manifest, env-parity, & secret cepat)",
        "btn_run": "Run Audit",
        "btn_open_md": "Buka Scorecard (.md)",
        "sum_comp": "Komponen: {n}",
        "sum_healthy": "Healthy: {n}",
        "sum_rem": "Remediation: {n}",
        "sum_quar": "Quarantined: {n}",
        "sum_find": "Temuan Solusi: {n}",
        "tab_scorecard": "Codebase Health Scorecard",
        "tab_global": "Global Checks & Tools",
        "tab_remediation": "Solusi & AI Fix",
        "tab_markdown": "Laporan Markdown",
        "tab_settings": "Pengaturan AI (Opsional)",
        "col_path": "Path",
        "col_stack": "Bahasa / Stack",
        "col_manifest": "Manifest",
        "col_lockfile": "Lockfile",
        "col_status": "Status",
        "col_summary": "Ringkasan Cek",
        "col_category": "Kategori",
        "col_item": "Item / Tool",
        "col_detail": "Detail",
        "col_level": "Level",
        "col_finding": "Temuan / Masalah",
        "grp_quick_fix": "1-Click Safe Fix (Offline — Tanpa API Key)",
        "btn_sync_env": "Sync .env.example",
        "btn_guardrails": "Pasang Guardrails Hybrid",
        "btn_pkg_fix": "Jalankan Package Audit Fix",
        "btn_rollback": "Rollback Backup Terakhir",
        "lbl_ctx_file": "File Konteks (Opsional):",
        "btn_pick_file": "Pilih File...",
        "btn_ask_ai": "Analisis Solusi AI (BYOK)",
        "btn_apply_patch": "Terapkan Patch & Verifikasi",
        "grp_ai_cfg": "Mode Asisten Solusi (BYOK — Tersimpan Lokal di %APPDATA%\\SecureCode)",
        "lbl_provider": "Mode Provider:",
        "lbl_api_key": "API Key (Opsional):",
        "chk_show_key": "Tampilkan",
        "btn_paste": "Paste",
        "lbl_model": "Model AI:",
        "lbl_base_url": "Base URL (Ollama / OpenAI):",
        "btn_save_cfg": "Simpan Pengaturan",
        "btn_test_cfg": "Test Koneksi AI",
        "btn_offline_cfg": "Pakai Mode Offline (Tanpa Key)",
        "ai_note": (
            "Catatan Keamanan:\n"
            "• API Key Anda tidak pernah disimpan di dalam folder repo Git.\n"
            "• Mode 'none' tetap mendukung Playbook Solusi Offline & 1-Click Safe Fix tanpa biaya API.\n"
            "• Sebelum mengirim cuplikan kode ke AI eksternal, Secret Redaction Guard otomatis menyensor token/password.\n"
            "• Pilih 'ollama' (http://localhost:11434/v1) jika ingin memakai model AI lokal gratis 100% offline."
        ),
        "mode_offline": "Mode: Offline Playbook (Tanpa API Key)",
        "mode_ollama": "Mode: Ollama Lokal ({model})",
        "mode_byok": "Mode: {prov} ({key_state})",
        "key_ok": "Key OK",
        "key_empty": "Key Kosong",
        "status_ready": "Siap. Pilih folder repo/proyek lalu klik Run Audit.",
        "status_scanning": "Memindai {target} ...",
        "status_done": "Selesai! {comp} komponen dipindai, {find} saran perbaikan tersedia.",
        "status_fail": "Audit gagal.",
        "sol_clean": "Tidak ada temuan! Seluruh modul sehat dan bersih.",
        "sol_pick": "Pilih salah satu temuan di sebelah kiri untuk melihat catatan solusi offline atau analisis AI.",
    },
    "en": {
        "win_title": "SecureCode — Polyglot DevSecOps & Code Health Desktop (V2)",
        "app_header": "SecureCode Desktop — Scanner, Code Health & Remediation Assistant",
        "btn_report": "Report",
        "btn_remediation": "Remediation",
        "btn_ai_settings": "AI / API Key",
        "grp_target": "Target & Audit Settings",
        "lbl_repo": "Repo / Project Folder:",
        "lbl_out": "Report Output Folder:",
        "btn_browse": "Browse...",
        "chk_quick": "Quick Mode (skip heavy compile/test, run fast manifest, env-parity & secret checks)",
        "btn_run": "Run Audit",
        "btn_open_md": "Open Scorecard (.md)",
        "sum_comp": "Components: {n}",
        "sum_healthy": "Healthy: {n}",
        "sum_rem": "Remediation: {n}",
        "sum_quar": "Quarantined: {n}",
        "sum_find": "Findings: {n}",
        "tab_scorecard": "Codebase Health Scorecard",
        "tab_global": "Global Checks & Tools",
        "tab_remediation": "Remediation & AI Fix",
        "tab_markdown": "Markdown Report",
        "tab_settings": "AI Settings (Optional)",
        "col_path": "Path",
        "col_stack": "Language / Stack",
        "col_manifest": "Manifest",
        "col_lockfile": "Lockfile",
        "col_status": "Status",
        "col_summary": "Check Summary",
        "col_category": "Category",
        "col_item": "Item / Tool",
        "col_detail": "Detail",
        "col_level": "Level",
        "col_finding": "Finding / Issue",
        "grp_quick_fix": "1-Click Safe Fix (Offline — No API Key Required)",
        "btn_sync_env": "Sync .env.example",
        "btn_guardrails": "Install Hybrid Guardrails",
        "btn_pkg_fix": "Run Package Audit Fix",
        "btn_rollback": "Rollback Last Snapshot",
        "lbl_ctx_file": "Context File (Optional):",
        "btn_pick_file": "Pick File...",
        "btn_ask_ai": "Analyze AI Fix (BYOK)",
        "btn_apply_patch": "Apply Patch & Verify",
        "grp_ai_cfg": "Remediation Assistant Mode (BYOK — Stored Locally in %APPDATA%\\SecureCode)",
        "lbl_provider": "Provider Mode:",
        "lbl_api_key": "API Key (Optional):",
        "chk_show_key": "Show",
        "btn_paste": "Paste",
        "lbl_model": "AI Model:",
        "lbl_base_url": "Base URL (Ollama / OpenAI):",
        "btn_save_cfg": "Save Settings",
        "btn_test_cfg": "Test AI Connection",
        "btn_offline_cfg": "Use Offline Mode (No Key)",
        "ai_note": (
            "Security Notes:\n"
            "• Your API Key is never stored inside any Git repository folder.\n"
            "• 'none' mode fully supports Offline Playbooks & 1-Click Safe Fixes with zero API cost.\n"
            "• Before sending code snippets to external AI, Secret Redaction Guard masks tokens and passwords.\n"
            "• Select 'ollama' (http://localhost:11434/v1) for 100% free, local offline AI."
        ),
        "mode_offline": "Mode: Offline Playbook (No API Key)",
        "mode_ollama": "Mode: Local Ollama ({model})",
        "mode_byok": "Mode: {prov} ({key_state})",
        "key_ok": "Key Ready",
        "key_empty": "No Key",
        "status_ready": "Ready. Choose a repo/project folder and click Run Audit.",
        "status_scanning": "Scanning {target} ...",
        "status_done": "Done! {comp} components scanned, {find} remediation items available.",
        "status_fail": "Audit failed.",
        "sol_clean": "No findings! All modules are healthy and clean.",
        "sol_pick": "Select a finding on the left to view offline remediation steps or analyze with AI.",
    },
}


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
        self.ai_cfg = remediation_engine.load_ai_config()
        self.lang = self.ai_cfg.language if self.ai_cfg.language in ("id", "en") else "id"

        default_dir = Path.cwd()
        if default_dir.name.lower() == "dist" and (default_dir.parent / "scripts").exists():
            default_dir = default_dir.parent

        self.target_var = tk.StringVar(value=str(default_dir))
        self.out_var = tk.StringVar(value=str(default_dir))
        self.quick_var = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar()
        self.ai_badge_var = tk.StringVar()
        self.lang_btn_var = tk.StringVar()

        self.last_md_path: Path | None = None
        self.last_tools: dict[str, bool] = {}
        self.last_global_checks: list[phase0_audit.CheckResult] = []
        self.last_components: list[phase0_audit.ComponentReport] = []
        self.last_findings: list[remediation_engine.FindingItem] = []
        self.pending_patch: dict[str, str] = {}
        self.selected_finding: remediation_engine.FindingItem | None = None
        self.has_scanned = False

        self.root.geometry("1120x750")
        self.root.minsize(920, 620)
        self._build_ui()
        self._apply_language()

    def _t(self, key: str, **kwargs: object) -> str:
        text = TRANSLATIONS[self.lang].get(key, key)
        return text.format(**kwargs) if kwargs else text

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
        self.lbl_app_header = ttk.Label(top_bar, font=("Segoe UI", 13, "bold"))
        self.lbl_app_header.pack(side=tk.LEFT)

        quick_nav = ttk.Frame(top_bar)
        quick_nav.pack(side=tk.RIGHT)
        self.btn_lang = ttk.Button(quick_nav, textvariable=self.lang_btn_var, width=9, command=self._toggle_language)
        self.btn_lang.pack(side=tk.RIGHT, padx=(8, 0))
        self.btn_nav_ai = ttk.Button(quick_nav, command=lambda: self.tabs.select(4))
        self.btn_nav_ai.pack(side=tk.RIGHT, padx=(6, 0))
        self.btn_nav_rem = ttk.Button(quick_nav, command=lambda: self.tabs.select(2))
        self.btn_nav_rem.pack(side=tk.RIGHT, padx=(6, 0))
        self.btn_nav_rep = ttk.Button(quick_nav, command=lambda: self.tabs.select(3))
        self.btn_nav_rep.pack(side=tk.RIGHT, padx=(6, 0))

        badge_lbl = ttk.Label(quick_nav, textvariable=self.ai_badge_var, font=("Segoe UI", 9, "bold"), foreground="#1d4ed8", cursor="hand2")
        badge_lbl.pack(side=tk.RIGHT, padx=(0, 8))
        badge_lbl.bind("<Button-1>", lambda _e: self.tabs.select(4))

        # Target & Audit Settings
        self.form_frame = ttk.LabelFrame(main, padding=10)
        self.form_frame.pack(fill=tk.X, pady=(0, 8))
        self.form_frame.columnconfigure(1, weight=1)

        self.lbl_repo = ttk.Label(self.form_frame)
        self.lbl_repo.grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(self.form_frame, textvariable=self.target_var).grid(row=0, column=1, sticky="ew", pady=4)
        self.btn_browse_target = ttk.Button(self.form_frame, command=self._pick_target)
        self.btn_browse_target.grid(row=0, column=2, padx=(8, 0), pady=4)

        self.lbl_out = ttk.Label(self.form_frame)
        self.lbl_out.grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(self.form_frame, textvariable=self.out_var).grid(row=1, column=1, sticky="ew", pady=4)
        self.btn_browse_out = ttk.Button(self.form_frame, command=self._pick_output)
        self.btn_browse_out.grid(row=1, column=2, padx=(8, 0), pady=4)

        opts = ttk.Frame(self.form_frame)
        opts.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(6, 0))
        self.chk_quick = ttk.Checkbutton(opts, variable=self.quick_var)
        self.chk_quick.pack(side=tk.LEFT)

        btns = ttk.Frame(opts)
        btns.pack(side=tk.RIGHT)
        self.open_btn = ttk.Button(btns, command=self._open_report, state=tk.DISABLED)
        self.open_btn.pack(side=tk.RIGHT, padx=(8, 0))
        self.run_btn = ttk.Button(btns, command=self._start_audit)
        self.run_btn.pack(side=tk.RIGHT)

        # Summary strip
        summary = ttk.Frame(main)
        summary.pack(fill=tk.X, pady=(0, 8))
        self.lbl_total = ttk.Label(summary, font=("Segoe UI", 9, "bold"))
        self.lbl_total.pack(side=tk.LEFT, padx=(0, 16))
        self.lbl_healthy = ttk.Label(summary, foreground="#15803d", font=("Segoe UI", 9, "bold"))
        self.lbl_healthy.pack(side=tk.LEFT, padx=(0, 16))
        self.lbl_remediation = ttk.Label(summary, foreground="#b45309", font=("Segoe UI", 9, "bold"))
        self.lbl_remediation.pack(side=tk.LEFT, padx=(0, 16))
        self.lbl_quarantined = ttk.Label(summary, foreground="#b91c1c", font=("Segoe UI", 9, "bold"))
        self.lbl_quarantined.pack(side=tk.LEFT, padx=(0, 16))
        self.lbl_findings = ttk.Label(summary, foreground="#7c3aed", font=("Segoe UI", 9, "bold"))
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
        self.tabs.add(tab_comp, text="")
        cols = ("path", "ecosystem", "manifest", "lockfile", "health", "summary")
        self.comp_tree = ttk.Treeview(tab_comp, columns=cols, show="headings")
        for col, width in [("path", 180), ("ecosystem", 120), ("manifest", 110), ("lockfile", 130), ("health", 100), ("summary", 320)]:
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
        self.tabs.add(tab_global, text="")
        self.global_tree = ttk.Treeview(tab_global, columns=("category", "name", "status", "detail"), show="headings")
        for col, w in [("category", 120), ("name", 180), ("status", 100), ("detail", 520)]:
            self.global_tree.column(col, width=w, anchor="w")
        g_scroll = ttk.Scrollbar(tab_global, orient=tk.VERTICAL, command=self.global_tree.yview)
        self.global_tree.configure(yscrollcommand=g_scroll.set)
        self.global_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        g_scroll.pack(side=tk.RIGHT, fill=tk.Y)

    def _build_remediation_tab(self) -> None:
        tab_rem = ttk.Frame(self.tabs, padding=6)
        self.tabs.add(tab_rem, text="")

        self.action_bar = ttk.LabelFrame(tab_rem, padding=6)
        self.action_bar.pack(fill=tk.X, pady=(0, 6))
        self.btn_sync_env = ttk.Button(self.action_bar, command=self._action_sync_env)
        self.btn_sync_env.pack(side=tk.LEFT, padx=(0, 6))
        self.btn_guardrails = ttk.Button(self.action_bar, command=self._action_install_guardrails)
        self.btn_guardrails.pack(side=tk.LEFT, padx=(0, 6))
        self.btn_pkg_fix = ttk.Button(self.action_bar, command=self._action_package_fix)
        self.btn_pkg_fix.pack(side=tk.LEFT, padx=(0, 6))
        self.btn_rollback = ttk.Button(self.action_bar, command=self._action_rollback)
        self.btn_rollback.pack(side=tk.RIGHT)

        paned = ttk.PanedWindow(tab_rem, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(paned, padding=(0, 0, 6, 0))
        paned.add(left, weight=1)
        self.find_tree = ttk.Treeview(left, columns=("sev", "title"), show="headings")
        self.find_tree.column("sev", width=65, anchor="w")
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
        self.lbl_ctx_file = ttk.Label(ai_ctrl)
        self.lbl_ctx_file.pack(side=tk.LEFT)
        self.ctx_file_var = tk.StringVar()
        ttk.Entry(ai_ctrl, textvariable=self.ctx_file_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6)
        self.btn_pick_file = ttk.Button(ai_ctrl, command=self._pick_ctx_file)
        self.btn_pick_file.pack(side=tk.LEFT, padx=(0, 6))
        self.ai_ask_btn = ttk.Button(ai_ctrl, command=self._ask_ai)
        self.ai_ask_btn.pack(side=tk.LEFT, padx=(0, 6))
        self.apply_patch_btn = ttk.Button(ai_ctrl, command=self._apply_ai_patch, state=tk.DISABLED)
        self.apply_patch_btn.pack(side=tk.LEFT)

        self.sol_text = scrolledtext.ScrolledText(right, wrap=tk.WORD, font=("Consolas", 9))
        self.sol_text.pack(fill=tk.BOTH, expand=True)

    def _build_markdown_tab(self) -> None:
        tab_md = ttk.Frame(self.tabs, padding=6)
        self.tabs.add(tab_md, text="")
        self.md_text = scrolledtext.ScrolledText(tab_md, wrap=tk.WORD, font=("Consolas", 9))
        self.md_text.pack(fill=tk.BOTH, expand=True)

    def _build_settings_tab(self) -> None:
        tab_set = ttk.Frame(self.tabs, padding=14)
        self.tabs.add(tab_set, text="")

        self.cfg_box = ttk.LabelFrame(tab_set, padding=12)
        self.cfg_box.pack(fill=tk.X)
        self.cfg_box.columnconfigure(1, weight=1)

        self.prov_var = tk.StringVar(value=self.ai_cfg.provider)
        self.key_var = tk.StringVar(value=self.ai_cfg.api_key)
        self.model_var = tk.StringVar(value=self.ai_cfg.model)
        self.url_var = tk.StringVar(value=self.ai_cfg.base_url)

        self.lbl_provider = ttk.Label(self.cfg_box)
        self.lbl_provider.grid(row=0, column=0, sticky="w", padx=(0, 10), pady=6)
        ttk.Combobox(
            self.cfg_box,
            textvariable=self.prov_var,
            values=["none", "gemini", "ollama", "openai_compatible"],
            state="readonly",
        ).grid(row=0, column=1, sticky="w", pady=6)

        self.lbl_api_key = ttk.Label(self.cfg_box)
        self.lbl_api_key.grid(row=1, column=0, sticky="w", padx=(0, 10), pady=6)
        key_row = ttk.Frame(self.cfg_box)
        key_row.grid(row=1, column=1, sticky="ew", pady=6)
        key_row.columnconfigure(0, weight=1)
        self.show_key_var = tk.BooleanVar(value=False)
        self.key_entry = ttk.Entry(key_row, textvariable=self.key_var, show="*")
        self.key_entry.grid(row=0, column=0, sticky="ew")
        self.chk_show_key = ttk.Checkbutton(key_row, variable=self.show_key_var, command=self._toggle_key_visibility)
        self.chk_show_key.grid(row=0, column=1, padx=(6, 0))
        self.btn_paste = ttk.Button(key_row, command=self._paste_api_key)
        self.btn_paste.grid(row=0, column=2, padx=(6, 0))

        self.lbl_model = ttk.Label(self.cfg_box)
        self.lbl_model.grid(row=2, column=0, sticky="w", padx=(0, 10), pady=6)
        ttk.Entry(self.cfg_box, textvariable=self.model_var).grid(row=2, column=1, sticky="ew", pady=6)

        self.lbl_base_url = ttk.Label(self.cfg_box)
        self.lbl_base_url.grid(row=3, column=0, sticky="w", padx=(0, 10), pady=6)
        ttk.Entry(self.cfg_box, textvariable=self.url_var).grid(row=3, column=1, sticky="ew", pady=6)

        act = ttk.Frame(self.cfg_box)
        act.grid(row=4, column=0, columnspan=2, sticky="w", pady=(10, 0))
        self.btn_save_cfg = ttk.Button(act, command=self._save_ai_settings)
        self.btn_save_cfg.pack(side=tk.LEFT, padx=(0, 8))
        self.btn_test_cfg = ttk.Button(act, command=self._test_ai_conn)
        self.btn_test_cfg.pack(side=tk.LEFT, padx=(0, 8))
        self.btn_offline_cfg = ttk.Button(act, command=self._reset_offline)
        self.btn_offline_cfg.pack(side=tk.LEFT)

        self.lbl_ai_note = ttk.Label(tab_set, justify="left", padding=(4, 12))
        self.lbl_ai_note.pack(anchor="w")

    def _toggle_language(self) -> None:
        self.lang = "en" if self.lang == "id" else "id"
        self.ai_cfg.language = self.lang
        remediation_engine.save_ai_config(self.ai_cfg)
        if self.has_scanned:
            target = Path(self.target_var.get()).resolve()
            self.last_findings = remediation_engine.build_offline_findings(
                target, self.last_tools, self.last_global_checks, self.last_components, lang=self.lang
            )
            self._populate_findings_tree()
        self._apply_language()

    def _apply_language(self) -> None:
        self.root.title(self._t("win_title"))
        self.lbl_app_header.configure(text=self._t("app_header"))
        self.lang_btn_var.set("Lang: EN" if self.lang == "en" else "Lang: ID")
        self.btn_nav_rep.configure(text=self._t("btn_report"))
        self.btn_nav_rem.configure(text=self._t("btn_remediation"))
        self.btn_nav_ai.configure(text=self._t("btn_ai_settings"))

        self.form_frame.configure(text=self._t("grp_target"))
        self.lbl_repo.configure(text=self._t("lbl_repo"))
        self.lbl_out.configure(text=self._t("lbl_out"))
        self.btn_browse_target.configure(text=self._t("btn_browse"))
        self.btn_browse_out.configure(text=self._t("btn_browse"))
        self.chk_quick.configure(text=self._t("chk_quick"))
        self.run_btn.configure(text=self._t("btn_run"))
        self.open_btn.configure(text=self._t("btn_open_md"))

        self.tabs.tab(0, text=self._t("tab_scorecard"))
        self.tabs.tab(1, text=self._t("tab_global"))
        self.tabs.tab(2, text=self._t("tab_remediation"))
        self.tabs.tab(3, text=self._t("tab_markdown"))
        self.tabs.tab(4, text=self._t("tab_settings"))

        for col, key in [
            ("path", "col_path"),
            ("ecosystem", "col_stack"),
            ("manifest", "col_manifest"),
            ("lockfile", "col_lockfile"),
            ("health", "col_status"),
            ("summary", "col_summary"),
        ]:
            self.comp_tree.heading(col, text=self._t(key))

        for col, key in [
            ("category", "col_category"),
            ("name", "col_item"),
            ("status", "col_status"),
            ("detail", "col_detail"),
        ]:
            self.global_tree.heading(col, text=self._t(key))

        self.find_tree.heading("sev", text=self._t("col_level"))
        self.find_tree.heading("title", text=self._t("col_finding"))

        self.action_bar.configure(text=self._t("grp_quick_fix"))
        self.btn_sync_env.configure(text=self._t("btn_sync_env"))
        self.btn_guardrails.configure(text=self._t("btn_guardrails"))
        self.btn_pkg_fix.configure(text=self._t("btn_pkg_fix"))
        self.btn_rollback.configure(text=self._t("btn_rollback"))
        self.lbl_ctx_file.configure(text=self._t("lbl_ctx_file"))
        self.btn_pick_file.configure(text=self._t("btn_pick_file"))
        self.ai_ask_btn.configure(text=self._t("btn_ask_ai"))
        self.apply_patch_btn.configure(text=self._t("btn_apply_patch"))

        self.cfg_box.configure(text=self._t("grp_ai_cfg"))
        self.lbl_provider.configure(text=self._t("lbl_provider"))
        self.lbl_api_key.configure(text=self._t("lbl_api_key"))
        self.chk_show_key.configure(text=self._t("chk_show_key"))
        self.btn_paste.configure(text=self._t("btn_paste"))
        self.lbl_model.configure(text=self._t("lbl_model"))
        self.lbl_base_url.configure(text=self._t("lbl_base_url"))
        self.btn_save_cfg.configure(text=self._t("btn_save_cfg"))
        self.btn_test_cfg.configure(text=self._t("btn_test_cfg"))
        self.btn_offline_cfg.configure(text=self._t("btn_offline_cfg"))
        self.lbl_ai_note.configure(text=self._t("ai_note"))

        self._refresh_ai_badge()
        self._refresh_summary_labels()
        if not self.has_scanned:
            self.status_var.set(self._t("status_ready"))
        else:
            self.status_var.set(self._t("status_done", comp=len(self.last_components), find=len(self.last_findings)))

    def _refresh_summary_labels(self) -> None:
        if not self.has_scanned:
            self.lbl_total.configure(text=self._t("sum_comp", n="-"))
            self.lbl_healthy.configure(text=self._t("sum_healthy", n="-"))
            self.lbl_remediation.configure(text=self._t("sum_rem", n="-"))
            self.lbl_quarantined.configure(text=self._t("sum_quar", n="-"))
            self.lbl_findings.configure(text=self._t("sum_find", n="-"))
            return
        healthy = sum(1 for c in self.last_components if c.health_status == "Healthy")
        rem = sum(1 for c in self.last_components if c.health_status == "Remediation")
        quar = sum(1 for c in self.last_components if c.health_status == "Quarantined")
        self.lbl_total.configure(text=self._t("sum_comp", n=len(self.last_components)))
        self.lbl_healthy.configure(text=self._t("sum_healthy", n=healthy))
        self.lbl_remediation.configure(text=self._t("sum_rem", n=rem))
        self.lbl_quarantined.configure(text=self._t("sum_quar", n=quar))
        self.lbl_findings.configure(text=self._t("sum_find", n=len(self.last_findings)))

    def _refresh_ai_badge(self) -> None:
        if self.ai_cfg.provider == "none":
            self.ai_badge_var.set(self._t("mode_offline"))
        elif self.ai_cfg.provider == "ollama":
            self.ai_badge_var.set(self._t("mode_ollama", model=self.ai_cfg.model))
        else:
            key_state = self._t("key_ok") if self.ai_cfg.api_key else self._t("key_empty")
            self.ai_badge_var.set(self._t("mode_byok", prov=self.ai_cfg.provider, key_state=key_state))

    def _save_ai_settings(self) -> None:
        self.ai_cfg = remediation_engine.AIConfig(
            provider=self.prov_var.get().strip(),
            api_key=self.key_var.get().strip(),
            model=self.model_var.get().strip() or "gemini-2.5-flash",
            base_url=self.url_var.get().strip() or "http://localhost:11434/v1",
            language=self.lang,
        )
        path = remediation_engine.save_ai_config(self.ai_cfg)
        self._refresh_ai_badge()
        messagebox.showinfo(self._t("btn_save_cfg"), f"Saved:\n{path}")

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
            messagebox.showwarning("Clipboard", "No API key text found in clipboard.")

    def _test_ai_conn(self) -> None:
        cfg = remediation_engine.AIConfig(
            provider=self.prov_var.get().strip(),
            api_key=self.key_var.get().strip(),
            model=self.model_var.get().strip() or "gemini-2.5-flash",
            base_url=self.url_var.get().strip() or "http://localhost:11434/v1",
            language=self.lang,
        )
        ok, msg = remediation_engine.test_ai_connection(cfg)
        if ok:
            messagebox.showinfo(self._t("btn_test_cfg"), msg)
        else:
            messagebox.showerror(self._t("btn_test_cfg"), msg)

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
            messagebox.showerror("Invalid Folder", f"Target folder not found:\n{target}")
            return

        self.run_btn.configure(state=tk.DISABLED)
        self.open_btn.configure(state=tk.DISABLED)
        self.progress.start(10)
        self.status_var.set(self._t("status_scanning", target=target))

        threading.Thread(target=self._run_worker, args=(target, out_dir, self.quick_var.get(), self.lang), daemon=True).start()

    def _run_worker(self, target: Path, out_dir: Path, quick: bool, lang: str) -> None:
        try:
            out_dir.mkdir(parents=True, exist_ok=True)
            tools = phase0_audit.detect_security_tools()
            global_checks = [
                phase0_audit.check_conflict_markers(target),
                phase0_audit.check_json_files(target),
                phase0_audit.scan_builtin_secrets(target),
            ] + phase0_audit.run_optional_security_baselines(target, tools)
            components = phase0_audit.discover_components(target, run_heavy=not quick)
            findings = remediation_engine.build_offline_findings(target, tools, global_checks, components, lang=lang)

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

    def _populate_findings_tree(self) -> None:
        for item in self.find_tree.get_children():
            self.find_tree.delete(item)
        for idx, f in enumerate(self.last_findings):
            self.find_tree.insert("", tk.END, iid=str(idx), values=(f.severity, f.title))
        self.sol_text.delete("1.0", tk.END)
        self.sol_text.insert("1.0", self._t("sol_clean") if not self.last_findings else self._t("sol_pick"))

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
        self.has_scanned = True
        self.last_md_path = md_path
        self.last_tools = tools
        self.last_global_checks = global_checks
        self.last_components = components
        self.last_findings = findings
        self.open_btn.configure(state=tk.NORMAL)

        for tree in (self.comp_tree, self.global_tree):
            for item in tree.get_children():
                tree.delete(item)

        self._refresh_summary_labels()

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
                values=("Local CLI", tool_name, "Installed" if installed else "Missing", "PATH" if installed else "Optional"),
            )

        self._populate_findings_tree()
        self.md_text.delete("1.0", tk.END)
        self.md_text.insert("1.0", md_content)
        self.status_var.set(self._t("status_done", comp=len(components), find=len(findings)))

    def _on_error(self, err_msg: str) -> None:
        self.progress.stop()
        self.run_btn.configure(state=tk.NORMAL)
        self.status_var.set(self._t("status_fail"))
        messagebox.showerror("Audit Error", err_msg)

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

        heading_steps = "Offline Remediation Steps (No API Key):" if self.lang == "en" else "Catatan Solusi (Mode Offline — Tanpa API Key):"
        lines = [
            f"=== [{item.severity}] {item.title} ===",
            f"Category : {item.category}" if self.lang == "en" else f"Kategori : {item.category}",
            f"Path     : {item.target_path}",
            "",
            "Details:" if self.lang == "en" else "Detail Temuan:",
            item.detail,
            "",
            heading_steps,
        ]
        for s in item.offline_steps:
            lines.append(f"  • {s}")
        self.sol_text.delete("1.0", tk.END)
        self.sol_text.insert("1.0", "\n".join(lines))

    def _action_sync_env(self) -> None:
        target = Path(self.target_var.get()).resolve()
        if not self.last_components:
            messagebox.showinfo("Info", "Run Audit first." if self.lang == "en" else "Jalankan Run Audit terlebih dahulu.")
            return
        prompt = f"Append missing env keys to {target / '.env.example'}? (Auto-backup enabled)." if self.lang == "en" else f"Tambahkan variabel env yang kurang ke {target / '.env.example'}? (Backup otomatis dibuat)."
        if not messagebox.askyesno(self._t("btn_sync_env"), prompt):
            return
        ok, msg = remediation_engine.sync_env_example(target, self.last_components)
        messagebox.showinfo(self._t("btn_sync_env"), msg)
        if ok:
            self._start_audit()

    def _action_install_guardrails(self) -> None:
        target = Path(self.target_var.get()).resolve()
        templates_root = get_templates_root()
        prompt = f"Copy Phase 1-6 templates (non-destructive) to:\n{target}?" if self.lang == "en" else f"Salin file template Fase 1-6 (yang belum ada) ke:\n{target}?"
        if not messagebox.askyesno(self._t("btn_guardrails"), prompt):
            return
        ok, msg = remediation_engine.install_hybrid_guardrails(target, templates_root)
        messagebox.showinfo(self._t("btn_guardrails"), msg)
        if ok:
            self._start_audit()

    def _action_package_fix(self) -> None:
        target = Path(self.target_var.get()).resolve()
        prompt = f"Run npm audit fix / go mod tidy (non-breaking) in:\n{target}?" if self.lang == "en" else f"Jalankan npm audit fix / go mod tidy (non-breaking) di:\n{target}?"
        if not messagebox.askyesno(self._t("btn_pkg_fix"), prompt):
            return
        self.status_var.set("Running package audit fix ..." if self.lang == "en" else "Menjalankan package audit fix ...")
        self.progress.start(10)

        def worker() -> None:
            ok, msg = remediation_engine.run_safe_audit_fix(target)
            self.root.after(0, self._on_pkg_fix_done, ok, msg)

        threading.Thread(target=worker, daemon=True).start()

    def _on_pkg_fix_done(self, ok: bool, msg: str) -> None:
        self.progress.stop()
        self.status_var.set("Done." if self.lang == "en" else "Selesai.")
        messagebox.showinfo(self._t("btn_pkg_fix"), msg)

    def _action_rollback(self) -> None:
        prompt = "Restore the last modified file from snapshot backup?" if self.lang == "en" else "Kembalikan file terakhir dari backup snapshot?"
        if not messagebox.askyesno(self._t("btn_rollback"), prompt):
            return
        ok, msg = remediation_engine.restore_last_snapshot()
        messagebox.showinfo(self._t("btn_rollback"), msg)

    def _ask_ai(self) -> None:
        if not self.selected_finding:
            messagebox.showinfo("Info", "Select a finding on the left first." if self.lang == "en" else "Pilih salah satu temuan di daftar kiri terlebih dahulu.")
            return
        if self.ai_cfg.provider == "none":
            msg = (
                "Offline mode is active (no API key). Use Offline Steps & 1-Click Safe Fix, or set an API key / Ollama in 'AI Settings (Optional)'."
                if self.lang == "en"
                else "API Key belum diset (Mode Offline). Anda tetap bisa memakai Catatan Solusi Offline & 1-Click Fix, atau isi API Key / pilih Ollama di tab 'Pengaturan AI (Opsional)'."
            )
            messagebox.showinfo("Offline Mode", msg)
            return

        ctx = Path(self.ctx_file_var.get()).resolve() if self.ctx_file_var.get().strip() else None
        self.ai_ask_btn.configure(state=tk.DISABLED)
        self.progress.start(10)
        self.status_var.set(f"Requesting AI advice from {self.ai_cfg.provider} (Secret Redaction active) ...")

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
        self.status_var.set("Done." if self.lang == "en" else "Selesai.")
        if err or res is None:
            messagebox.showerror("AI Remediation Error", err or "Invalid response.")
            return

        self.sol_text.insert(tk.END, "\n\n================ AI REMEDIATION (BYOK) ================\n")
        if res.get("explanation"):
            self.sol_text.insert(tk.END, f"\nExplanation:\n{res['explanation']}\n")
        if res.get("steps"):
            self.sol_text.insert(tk.END, f"\nSteps:\n{res['steps']}\n")
        if res.get("diff"):
            self.sol_text.insert(tk.END, f"\nPatch Preview (Unified Diff):\n{res['diff']}\n")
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
        prompt = f"Apply patch to file and verify?\n{ctx_path}" if self.lang == "en" else f"Terapkan patch ke file berikut dan verifikasi ulang?\n{ctx_path}"
        if not messagebox.askyesno(self._t("btn_apply_patch"), prompt):
            return
        ok, msg = remediation_engine.apply_patch_and_verify(
            ctx_path,
            self.pending_patch["old_code"],
            self.pending_patch["new_code"],
            target_root,
        )
        if ok and self.selected_finding:
            remediation_engine.save_knowledge_entry(self.selected_finding.id, self.pending_patch.get("explanation", "AI patch applied"))
        messagebox.showinfo(self._t("btn_apply_patch"), msg)
        self.apply_patch_btn.configure(state=tk.DISABLED)


def main() -> int:
    root = tk.Tk()
    SecureCodeApp(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
