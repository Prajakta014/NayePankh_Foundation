"""
NayePankh Foundation - Main Application UI
"""

import tkinter as tk
from tkinter import ttk, messagebox
from db.database import initialize_db, get_summary_stats
from ui.volunteers import VolunteersTab
from ui.donations import DonationsTab
from ui.programs import ProgramsTab
from ui.beneficiaries import BeneficiariesTab
from ui.reports import ReportsTab

# ── Color palette ──────────────────────────────────────────────────────────────
BG         = "#F7F9FC"
SIDEBAR_BG = "#1A3557"
ACCENT     = "#F47B20"
WHITE      = "#FFFFFF"
TEXT_DARK  = "#1A3557"
TEXT_LIGHT = "#FFFFFF"
CARD_BG    = "#FFFFFF"
BORDER     = "#D0DCE8"


class NayePankhApp:
    def __init__(self, root: tk.Tk):
        initialize_db()
        self.root = root
        self.root.title("NayePankh Foundation — Management System")
        self.root.geometry("1200x720")
        self.root.configure(bg=BG)
        self.root.resizable(True, True)
        self._setup_styles()
        self._build_layout()

    # ── Styles ─────────────────────────────────────────────────────────────────
    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", font=("Helvetica", 10, "bold"),
                        padding=[16, 8], background=BORDER, foreground=TEXT_DARK)
        style.map("TNotebook.Tab",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", WHITE)])
        style.configure("Treeview", font=("Helvetica", 10), rowheight=28,
                        background=WHITE, fieldbackground=WHITE, foreground=TEXT_DARK)
        style.configure("Treeview.Heading", font=("Helvetica", 10, "bold"),
                        background=SIDEBAR_BG, foreground=WHITE)
        style.map("Treeview", background=[("selected", ACCENT)],
                  foreground=[("selected", WHITE)])
        style.configure("TButton", font=("Helvetica", 10, "bold"),
                        padding=[10, 6])
        style.configure("TEntry", padding=6)
        style.configure("TLabel", background=BG, foreground=TEXT_DARK)
        style.configure("TFrame", background=BG)

    # ── Layout ─────────────────────────────────────────────────────────────────
    def _build_layout(self):
        # Header
        header = tk.Frame(self.root, bg=SIDEBAR_BG, height=64)
        header.pack(fill=tk.X, side=tk.TOP)
        header.pack_propagate(False)

        tk.Label(header, text="🕊  NayePankh Foundation",
                 font=("Helvetica", 18, "bold"),
                 bg=SIDEBAR_BG, fg=WHITE).pack(side=tk.LEFT, padx=24, pady=14)
        tk.Label(header, text="Empowering Young Wings",
                 font=("Helvetica", 11, "italic"),
                 bg=SIDEBAR_BG, fg="#A8C4E0").pack(side=tk.LEFT, padx=4)

        # Dashboard stats strip
        self.stats_frame = tk.Frame(self.root, bg=ACCENT, height=44)
        self.stats_frame.pack(fill=tk.X)
        self.stats_frame.pack_propagate(False)
        self._render_stats()

        # Notebook tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=12, pady=10)

        self._add_tab("👥  Volunteers",   VolunteersTab)
        self._add_tab("💰  Donations",    DonationsTab)
        self._add_tab("📋  Programs",     ProgramsTab)
        self._add_tab("🌱  Beneficiaries", BeneficiariesTab)
        self._add_tab("📊  Reports",      ReportsTab)

        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_change)

    def _add_tab(self, label, TabClass):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text=label)
        TabClass(frame, refresh_stats=self._render_stats)

    def _render_stats(self):
        for w in self.stats_frame.winfo_children():
            w.destroy()
        stats = get_summary_stats()
        items = [
            ("🙋 Active Volunteers", stats["active_volunteers"]),
            ("💵 Total Donations", f"₹{stats['total_donations']:,.0f}"),
            ("📌 Active Programs",  stats["active_programs"]),
            ("🌿 Beneficiaries",    stats["total_beneficiaries"]),
        ]
        for label, value in items:
            f = tk.Frame(self.stats_frame, bg=ACCENT)
            f.pack(side=tk.LEFT, padx=24, pady=6)
            tk.Label(f, text=f"{label}: ", font=("Helvetica", 10),
                     bg=ACCENT, fg=WHITE).pack(side=tk.LEFT)
            tk.Label(f, text=str(value), font=("Helvetica", 10, "bold"),
                     bg=ACCENT, fg=WHITE).pack(side=tk.LEFT)

    def _on_tab_change(self, event):
        self._render_stats()
