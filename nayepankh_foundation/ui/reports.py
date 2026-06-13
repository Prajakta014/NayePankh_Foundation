"""
Reports Tab — summary statistics + CSV export
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import os
from datetime import datetime
from db import database as db

BG     = "#F7F9FC"
ACCENT = "#F47B20"
WHITE  = "#FFFFFF"
DARK   = "#1A3557"
GREEN  = "#2E7D32"


class ReportsTab:
    def __init__(self, parent, refresh_stats=None):
        self.parent = parent
        self._build_ui()

    def _build_ui(self):
        tk.Label(self.parent, text="📊 Reports & Export",
                 font=("Helvetica", 14, "bold"),
                 bg=BG, fg=DARK).pack(anchor=tk.W, padx=16, pady=(14, 4))

        # ── Summary cards ─────────────────────────────────────────────────────
        cards_frame = tk.Frame(self.parent, bg=BG)
        cards_frame.pack(fill=tk.X, padx=16, pady=10)
        self._render_cards(cards_frame)

        ttk.Separator(self.parent, orient="horizontal").pack(fill=tk.X, padx=16, pady=8)

        # ── Donation breakdown ────────────────────────────────────────────────
        tk.Label(self.parent, text="Donations by Purpose",
                 font=("Helvetica", 12, "bold"),
                 bg=BG, fg=DARK).pack(anchor=tk.W, padx=16)

        cols = ("purpose", "count", "total")
        self.purpose_tree = ttk.Treeview(self.parent, columns=cols,
                                         show="headings", height=6)
        for c, name, w in [("purpose","Purpose",200), ("count","Donations",100), ("total","Total ₹",140)]:
            self.purpose_tree.heading(c, text=name)
            self.purpose_tree.column(c, width=w)
        self.purpose_tree.pack(fill=tk.X, padx=16, pady=4)
        self._load_purpose_breakdown()

        ttk.Separator(self.parent, orient="horizontal").pack(fill=tk.X, padx=16, pady=8)

        # ── Export buttons ────────────────────────────────────────────────────
        tk.Label(self.parent, text="Export Data to CSV",
                 font=("Helvetica", 12, "bold"),
                 bg=BG, fg=DARK).pack(anchor=tk.W, padx=16)

        btn_frame = tk.Frame(self.parent, bg=BG)
        btn_frame.pack(anchor=tk.W, padx=16, pady=8)

        for label, table in [
            ("👥 Volunteers",     "volunteers"),
            ("💰 Donations",      "donations"),
            ("📋 Programs",       "programs"),
            ("🌱 Beneficiaries",  "beneficiaries"),
        ]:
            ttk.Button(btn_frame, text=f"Export {label}",
                       command=lambda t=table: self._export_csv(t)).pack(
                side=tk.LEFT, padx=6)

        ttk.Button(btn_frame, text="📄 Full Report (All)",
                   command=self._export_all).pack(side=tk.LEFT, padx=6)

    def _render_cards(self, frame):
        stats = db.get_summary_stats()
        cards = [
            ("🙋 Active Volunteers", stats["active_volunteers"], "#1565C0"),
            ("💵 Total Raised",       f"₹{stats['total_donations']:,.0f}", GREEN),
            ("📌 Active Programs",    stats["active_programs"],  "#6A1B9A"),
            ("🌿 Beneficiaries",      stats["total_beneficiaries"], "#E65100"),
        ]
        for title, value, color in cards:
            card = tk.Frame(frame, bg=WHITE, relief=tk.FLAT, bd=0,
                            highlightbackground="#D0DCE8", highlightthickness=1)
            card.pack(side=tk.LEFT, padx=8, pady=4, ipadx=14, ipady=10)
            tk.Label(card, text=str(value), font=("Helvetica", 22, "bold"),
                     bg=WHITE, fg=color).pack()
            tk.Label(card, text=title, font=("Helvetica", 9),
                     bg=WHITE, fg="#555").pack()

    def _load_purpose_breakdown(self):
        import sqlite3
        from db.database import get_connection
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT purpose, COUNT(*) as cnt, COALESCE(SUM(amount),0) as total
            FROM donations
            GROUP BY purpose
            ORDER BY total DESC
        """)
        rows = cur.fetchall()
        conn.close()
        self.purpose_tree.delete(*self.purpose_tree.get_children())
        for r in rows:
            self.purpose_tree.insert("", tk.END,
                                     values=(r[0], r[1], f"₹{r[2]:,.0f}"))

    def _export_csv(self, table):
        rows = db.fetch_all(table)
        if not rows:
            messagebox.showinfo("Empty", f"No data in {table}.")
            return
        default = f"nayepankh_{table}_{datetime.now().strftime('%Y%m%d')}.csv"
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile=default,
        )
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        messagebox.showinfo("Export Success", f"Saved {len(rows)} records to:\n{path}")

    def _export_all(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile=f"nayepankh_full_report_{datetime.now().strftime('%Y%m%d')}.csv",
        )
        if not path:
            return
        tables = ["volunteers", "donations", "programs", "beneficiaries"]
        with open(path, "w", newline="", encoding="utf-8") as f:
            for table in tables:
                rows = db.fetch_all(table)
                if not rows:
                    continue
                f.write(f"\n=== {table.upper()} ===\n")
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
        messagebox.showinfo("Full Report Exported", f"All data saved to:\n{path}")
