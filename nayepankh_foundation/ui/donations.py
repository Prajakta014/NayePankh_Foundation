"""Donations Tab"""

from db import database as db
from ui.base_tab import BaseTab


FIELDS = [
    ("donor_name",   "Donor Name",     "entry", []),
    ("amount",       "Amount (₹)",     "entry", []),
    ("purpose",      "Purpose",        "entry", []),
    ("date",         "Date (YYYY-MM-DD)", "entry", []),
    ("payment_mode", "Payment Mode",   "combo",
     ["Online", "UPI", "Bank Transfer", "Cheque", "Cash"]),
    ("notes",        "Notes",          "text",  []),
]


class DonationsTab(BaseTab):
    TABLE = "donations"
    COLUMNS = [
        ("id",           "ID",      50),
        ("donor_name",   "Donor",  160),
        ("amount",       "Amount ₹", 100),
        ("purpose",      "Purpose", 140),
        ("date",         "Date",    100),
        ("payment_mode", "Mode",    110),
        ("notes",        "Notes",   180),
    ]
    FILTER_FIELDS = {"Payment Mode": ["Online", "UPI", "Bank Transfer", "Cheque", "Cash"]}

    def open_add_dialog(self):
        self._open_form("Add Donation", FIELDS,
                        on_submit=lambda d: db.insert_record(self.TABLE, d))

    def open_edit_dialog(self):
        if not self.selected_id:
            from tkinter import messagebox
            messagebox.showwarning("No Selection", "Select a record to edit.")
            return
        rows = db.fetch_all(self.TABLE)
        prefill = next((r for r in rows if r["id"] == self.selected_id), None)
        self._open_form("Edit Donation", FIELDS, prefill=prefill,
                        on_submit=lambda d: db.update_record(self.TABLE, self.selected_id, d))
