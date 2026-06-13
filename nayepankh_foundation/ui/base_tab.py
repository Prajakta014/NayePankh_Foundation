"""
Base tab mixin — shared table, search bar, CRUD buttons
"""

import tkinter as tk
from tkinter import ttk, messagebox
from db import database as db

BG     = "#F7F9FC"
ACCENT = "#F47B20"
WHITE  = "#FFFFFF"
DARK   = "#1A3557"
BORDER = "#D0DCE8"


class BaseTab:
    TABLE = ""
    COLUMNS = []           # list of (col_key, display_name, width)
    FILTER_FIELDS = {}     # {label: [options]}

    def __init__(self, parent, refresh_stats=None):
        self.parent = parent
        self.refresh_stats = refresh_stats
        self.selected_id = None
        self._build_ui()
        self.load_data()

    # ── UI scaffold ────────────────────────────────────────────────────────────
    def _build_ui(self):
        # Top bar: search + filters
        top = tk.Frame(self.parent, bg=BG)
        top.pack(fill=tk.X, pady=(8, 4), padx=8)

        tk.Label(top, text="🔍 Search:", bg=BG,
                 font=("Helvetica", 10)).pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.load_data())
        ttk.Entry(top, textvariable=self.search_var, width=28).pack(side=tk.LEFT, padx=(4, 16))

        # Dynamic filter dropdowns
        self.filter_vars = {}
        for label, options in self.FILTER_FIELDS.items():
            tk.Label(top, text=f"{label}:", bg=BG,
                     font=("Helvetica", 10)).pack(side=tk.LEFT)
            var = tk.StringVar(value="All")
            var.trace_add("write", lambda *_: self.load_data())
            combo = ttk.Combobox(top, textvariable=var,
                                 values=["All"] + options, width=14, state="readonly")
            combo.pack(side=tk.LEFT, padx=(4, 12))
            self.filter_vars[label] = (var, label.lower())

        ttk.Button(top, text="↺ Refresh", command=self.load_data).pack(side=tk.RIGHT)

        # Treeview
        tree_frame = tk.Frame(self.parent, bg=BG)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        cols = [c[0] for c in self.COLUMNS]
        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings", selectmode="browse")
        for key, name, width in self.COLUMNS:
            self.tree.heading(key, text=name,
                              command=lambda k=key: self._sort_column(k))
            self.tree.column(key, width=width, anchor=tk.W)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        self.tree.tag_configure("oddrow", background="#EEF3F9")

        # Bottom action buttons
        btn_bar = tk.Frame(self.parent, bg=BG)
        btn_bar.pack(fill=tk.X, padx=8, pady=(4, 8))

        ttk.Button(btn_bar, text="➕ Add",    command=self.open_add_dialog).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_bar, text="✏️ Edit",   command=self.open_edit_dialog).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_bar, text="🗑 Delete", command=self.delete_selected).pack(side=tk.LEFT, padx=4)

        self.status_label = tk.Label(btn_bar, text="", bg=BG, fg=DARK,
                                     font=("Helvetica", 9, "italic"))
        self.status_label.pack(side=tk.RIGHT, padx=8)

    # ── Data ───────────────────────────────────────────────────────────────────
    def load_data(self, *_):
        search = self.search_var.get().strip()
        filters = {}
        for label, (var, db_col) in self.filter_vars.items():
            val = var.get()
            if val != "All":
                filters[db_col] = val
        rows = db.fetch_all(self.TABLE, search=search, filters=filters)
        self.tree.delete(*self.tree.get_children())
        for i, row in enumerate(rows):
            tag = "oddrow" if i % 2 else ""
            vals = [row.get(c[0], "") for c in self.COLUMNS]
            self.tree.insert("", tk.END, iid=str(row["id"]), values=vals, tags=(tag,))
        self.status_label.config(text=f"{len(rows)} record(s)")

    def _on_select(self, event):
        sel = self.tree.selection()
        self.selected_id = int(sel[0]) if sel else None

    def _sort_column(self, col):
        items = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]
        items.sort()
        for idx, (_, k) in enumerate(items):
            self.tree.move(k, "", idx)

    def delete_selected(self):
        if not self.selected_id:
            messagebox.showwarning("No Selection", "Please select a record to delete.")
            return
        if messagebox.askyesno("Confirm Delete", "Delete this record?"):
            db.delete_record(self.TABLE, self.selected_id)
            self.selected_id = None
            self.load_data()
            if self.refresh_stats:
                self.refresh_stats()

    # ── Dialogs (overridden in subclasses) ────────────────────────────────────
    def open_add_dialog(self):
        pass

    def open_edit_dialog(self):
        pass

    # ── Generic form dialog helper ────────────────────────────────────────────
    def _open_form(self, title, fields, prefill=None, on_submit=None):
        """
        fields: list of (key, label, widget_type, options)
          widget_type: 'entry' | 'combo' | 'text'
        """
        dlg = tk.Toplevel(self.parent)
        dlg.title(title)
        dlg.grab_set()
        dlg.configure(bg=BG)
        dlg.resizable(False, False)

        vars_ = {}
        for row_idx, (key, label, wtype, opts) in enumerate(fields):
            tk.Label(dlg, text=label + ":", bg=BG,
                     font=("Helvetica", 10)).grid(row=row_idx, column=0,
                                                  sticky=tk.W, padx=14, pady=5)
            if wtype == "entry":
                var = tk.StringVar(value=prefill.get(key, "") if prefill else "")
                ttk.Entry(dlg, textvariable=var, width=34).grid(
                    row=row_idx, column=1, padx=14, pady=5)
                vars_[key] = var
            elif wtype == "combo":
                var = tk.StringVar(value=prefill.get(key, opts[0]) if prefill else opts[0])
                ttk.Combobox(dlg, textvariable=var, values=opts,
                             width=32, state="readonly").grid(
                    row=row_idx, column=1, padx=14, pady=5)
                vars_[key] = var
            elif wtype == "text":
                txt = tk.Text(dlg, width=34, height=3, font=("Helvetica", 10))
                txt.grid(row=row_idx, column=1, padx=14, pady=5)
                if prefill and prefill.get(key):
                    txt.insert("1.0", prefill[key])
                vars_[key] = txt

        def _submit():
            data = {}
            for key, _, wtype, _ in fields:
                if wtype == "text":
                    data[key] = vars_[key].get("1.0", tk.END).strip()
                else:
                    data[key] = vars_[key].get().strip()
            if on_submit:
                on_submit(data)
            dlg.destroy()
            self.load_data()
            if self.refresh_stats:
                self.refresh_stats()

        btn_row = len(fields)
        ttk.Button(dlg, text="💾 Save", command=_submit).grid(
            row=btn_row, column=0, padx=14, pady=12)
        ttk.Button(dlg, text="✖ Cancel", command=dlg.destroy).grid(
            row=btn_row, column=1, padx=14, pady=12)
        dlg.update_idletasks()
        w, h = dlg.winfo_width(), dlg.winfo_height()
        x = (dlg.winfo_screenwidth() - w) // 2
        y = (dlg.winfo_screenheight() - h) // 2
        dlg.geometry(f"+{x}+{y}")
