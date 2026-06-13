"""Volunteers Tab"""

from db import database as db
from ui.base_tab import BaseTab


FIELDS = [
    ("name",        "Full Name",    "entry", []),
    ("email",       "Email",        "entry", []),
    ("phone",       "Phone",        "entry", []),
    ("city",        "City",         "entry", []),
    ("skills",      "Skills",       "entry", []),
    ("joined_date", "Joined Date",  "entry", []),
    ("status",      "Status",       "combo", ["Active", "Inactive", "On Leave"]),
]


class VolunteersTab(BaseTab):
    TABLE = "volunteers"
    COLUMNS = [
        ("id",          "ID",          50),
        ("name",        "Name",       160),
        ("email",       "Email",      190),
        ("phone",       "Phone",      120),
        ("city",        "City",       110),
        ("skills",      "Skills",     170),
        ("joined_date", "Joined",     100),
        ("status",      "Status",      90),
    ]
    FILTER_FIELDS = {"Status": ["Active", "Inactive", "On Leave"]}

    def open_add_dialog(self):
        self._open_form("Add Volunteer", FIELDS,
                        on_submit=lambda d: db.insert_record(self.TABLE, d))

    def open_edit_dialog(self):
        if not self.selected_id:
            from tkinter import messagebox
            messagebox.showwarning("No Selection", "Select a record to edit.")
            return
        rows = db.fetch_all(self.TABLE)
        prefill = next((r for r in rows if r["id"] == self.selected_id), None)
        self._open_form("Edit Volunteer", FIELDS, prefill=prefill,
                        on_submit=lambda d: db.update_record(self.TABLE, self.selected_id, d))
