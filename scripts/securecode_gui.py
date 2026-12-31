#!/usr/bin/env python3
"""
SecureCode Desktop GUI (Tkinter) — Personal Windows/Desktop Runner for Phase 0 Polyglot Audit.
Can be run directly with Python or compiled to a standalone .exe via PyInstaller.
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

# Ensure local scripts directory is importable in both source and frozen modes
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import phase0_audit  # noqa: E402


class SecureCodeApp:
    """Tkinter desktop GUI wrapping phase0_audit polyglot security and health checks."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("SecureCode — Polyglot DevSecOps & Code Health Desktop")
        self.root.geometry("980x680")
        self.root.minsize(820, 560)

        self.target_var = tk.StringVar(value=str(Path.cwd()))
        self.out_var = tk.StringVar(value=str(Path.cwd()))
        self.quick_var = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar(value="Siap. Pilih folder repo/proyek lalu klik Run Audit.")
        self.last_md_path: Path | None = None

        self._build_ui()

    def _build_ui(self) -> None:
        style = ttk.Style()
        if "vista" in style.theme_names():
            style.theme_use("vista")
        elif "clam" in style.theme_names():
            style.theme_use("clam")

        main = ttk.Frame(self.root, padding=14)
        main.pack(fill=tk.BOTH, expand=True)

        header = ttk.Label(
            main,
            text="SecureCode Desktop — Multi-Language Vulnerability & Codebase Health Scanner",
            font=("Segoe UI", 13, "bold"),
        )
        header.pack(anchor="w", pady=(0, 10))

        # Path selectors
        form = ttk.LabelFrame(main, text="Target & Pengaturan Audit", padding=10)
        form.pack(fill=tk.X, pady=(0, 10))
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
        self.lbl_quarantined.pack(side=tk.LEFT)

        # Notebook tabs
        tabs = ttk.Notebook(main)
        tabs.pack(fill=tk.BOTH, expand=True)

        # Tab 1: Components Scorecard
        tab_comp = ttk.Frame(tabs, padding=6)
        tabs.add(tab_comp, text="Codebase Health Scorecard")
        cols = ("path", "ecosystem", "manifest", "lockfile", "health", "summary")
        self.comp_tree = ttk.Treeview(tab_comp, columns=cols, show="headings")
        headers = {
            "path": ("Path", 180),
            "ecosystem": ("Bahasa / Stack", 120),
            "manifest": ("Manifest", 110),
            "lockfile": ("Lockfile", 120),
            "health": ("Status", 100),
            "summary": ("Ringkasan Cek", 280),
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

        # Tab 2: Global Checks & CLI Tools
        tab_global = ttk.Frame(tabs, padding=6)
        tabs.add(tab_global, text="Global Checks & Tools")
        self.global_tree = ttk.Treeview(tab_global, columns=("category", "name", "status", "detail"), show="headings")
        for col, title, w in [
            ("category", "Kategori", 120),
            ("name", "Item / Tool", 180),
            ("status", "Status", 100),
            ("detail", "Detail", 480),
        ]:
            self.global_tree.heading(col, text=title)
            self.global_tree.column(col, width=w, anchor="w")
        g_scroll = ttk.Scrollbar(tab_global, orient=tk.VERTICAL, command=self.global_tree.yview)
        self.global_tree.configure(yscrollcommand=g_scroll.set)
        self.global_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        g_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Tab 3: Markdown Preview
        tab_md = ttk.Frame(tabs, padding=6)
        tabs.add(tab_md, text="Laporan Markdown")
        self.md_text = scrolledtext.ScrolledText(tab_md, wrap=tk.WORD, font=("Consolas", 9))
        self.md_text.pack(fill=tk.BOTH, expand=True)

        # Status bar
        status_bar = ttk.Frame(main)
        status_bar.pack(fill=tk.X, pady=(8, 0))
        ttk.Label(status_bar, textvariable=self.status_var).pack(side=tk.LEFT)
        self.progress = ttk.Progressbar(status_bar, mode="indeterminate", length=180)
        self.progress.pack(side=tk.RIGHT)

    def _pick_target(self) -> None:
        chosen = filedialog.askdirectory(initialdir=self.target_var.get() or ".")
        if chosen:
            self.target_var.set(chosen)
            self.out_var.set(chosen)

    def _pick_output(self) -> None:
        chosen = filedialog.askdirectory(initialdir=self.out_var.get() or ".")
        if chosen:
            self.out_var.set(chosen)

    def _open_report(self) -> None:
        if self.last_md_path and self.last_md_path.exists():
            if os.name == "nt":
                os.startfile(str(self.last_md_path))
            else:
                messagebox.showinfo("Lokasi Laporan", f"Laporan tersimpan di:\n{self.last_md_path}")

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

        worker = threading.Thread(
            target=self._run_worker,
            args=(target, out_dir, self.quick_var.get()),
            daemon=True,
        )
        worker.start()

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

            md_content = phase0_audit.render_markdown(target, tools, global_checks, components)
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

            self.root.after(0, self._on_complete, target, tools, global_checks, components, md_content, md_path)
        except Exception as exc:
            self.root.after(0, self._on_error, str(exc))

    def _on_complete(
        self,
        target: Path,
        tools: dict[str, bool],
        global_checks: list[phase0_audit.CheckResult],
        components: list[phase0_audit.ComponentReport],
        md_content: str,
        md_path: Path,
    ) -> None:
        self.progress.stop()
        self.run_btn.configure(state=tk.NORMAL)
        self.last_md_path = md_path
        self.open_btn.configure(state=tk.NORMAL)

        for item in self.comp_tree.get_children():
            self.comp_tree.delete(item)
        for item in self.global_tree.get_children():
            self.global_tree.delete(item)

        healthy = sum(1 for c in components if c.health_status == "Healthy")
        remediation = sum(1 for c in components if c.health_status == "Remediation")
        quarantined = sum(1 for c in components if c.health_status == "Quarantined")

        self.lbl_total.configure(text=f"Komponen: {len(components)}")
        self.lbl_healthy.configure(text=f"Healthy: {healthy}")
        self.lbl_remediation.configure(text=f"Remediation: {remediation}")
        self.lbl_quarantined.configure(text=f"Quarantined: {quarantined}")

        for comp in components:
            rel = os.path.relpath(comp.path, target)
            lock_txt = "Yes" if comp.lockfile_present else f"Missing ({comp.lockfile_expected})"
            summary_txt = "; ".join(f"{c.name}:{c.status}" for c in comp.checks)
            self.comp_tree.insert(
                "",
                tk.END,
                values=(rel, comp.ecosystem, comp.manifest, lock_txt, comp.health_status, summary_txt),
                tags=(comp.health_status,),
            )

        for chk in global_checks:
            self.global_tree.insert("", tk.END, values=("Global Check", chk.name, chk.status, chk.detail))
        for tool_name, installed in tools.items():
            self.global_tree.insert(
                "",
                tk.END,
                values=("Local CLI", tool_name, "Installed" if installed else "Missing", "Tersedia di PATH" if installed else "Opsional — install untuk scan penuh"),
            )

        self.md_text.delete("1.0", tk.END)
        self.md_text.insert("1.0", md_content)
        self.status_var.set(f"Selesai! Laporan tersimpan di {md_path}")

    def _on_error(self, err_msg: str) -> None:
        self.progress.stop()
        self.run_btn.configure(state=tk.NORMAL)
        self.status_var.set("Audit gagal.")
        messagebox.showerror("Error Audit", err_msg)


def main() -> int:
    root = tk.Tk()
    SecureCodeApp(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
