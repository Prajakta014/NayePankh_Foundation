"""Beneficiaries Tab"""

from db import database as db
from ui.base_tab import BaseTab


FIELDS = [
    ("name",          "Full Name",      "entry", []),
    ("age",           "Age",            "entry", []),
    ("gender",        "Gender",         "combo", ["Male", "Female", "Other"]),
    ("city",          "City",           "entry", []),
    ("program",       "Program",        "entry", []),
    ("support_type",  "Support Type",   "combo",
     ["Education", "Healthcare", "Food", "Scholarship", "Counseling", "Other"]),
    ("date_enrolled", "Date Enrolled",  "entry", []),
    ("notes",         "Notes",          "text",  []),
]


class BeneficiariesTab(BaseTab):
    TABLE = "beneficiaries"
    COLUMNS = [
        ("id",           "ID",        50),
        ("name",         "Name",     160),
        ("age",          "Age",       60),
        ("gender",       "Gender",    80),
        ("city",         "City",     110),
        ("program",      "Program",  160),
        ("support_type", "Support",  120),
        ("date_enrolled","Enrolled", 100),
    ]
    FILTER_FIELDS = {
        "Gender":  ["Male", "Female", "Other"],
        "Support": ["Education", "Healthcare", "Food", "Scholarship", "Counseling", "Other"],
    }

    def open_add_dialog(self):
        self._open_form("Add Beneficiary", FIELDS,
                        on_submit=lambda d: db.insert_record(self.TABLE, d))

    def open_edit_dialog(self):
        if not self.selected_id:
            from tkinter import messagebox
            messagebox.showwarning("No Selection", "Select a record to edit.")
            return
        rows = db.fetch_all(self.TABLE)
        prefill = next((r for r in rows if r["id"] == self.selected_id), None)
        self._open_form("Edit Beneficiary", FIELDS, prefill=prefill,
                        on_submit=lambda d: db.update_record(self.TABLE, self.selected_id, d))
