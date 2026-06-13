"""Programs Tab"""

from db import database as db
from ui.base_tab import BaseTab


FIELDS = [
    ("title",        "Program Title",     "entry", []),
    ("description",  "Description",       "text",  []),
    ("location",     "Location",          "entry", []),
    ("start_date",   "Start Date",        "entry", []),
    ("end_date",     "End Date",          "entry", []),
    ("beneficiaries","Beneficiaries",     "entry", []),
    ("status",       "Status",            "combo",
     ["Upcoming", "Active", "Completed", "Cancelled"]),
]


class ProgramsTab(BaseTab):
    TABLE = "programs"
    COLUMNS = [
        ("id",           "ID",         50),
        ("title",        "Program",   180),
        ("location",     "Location",  120),
        ("start_date",   "Start",     100),
        ("end_date",     "End",       100),
        ("beneficiaries","Reached",    80),
        ("status",       "Status",    100),
    ]
    FILTER_FIELDS = {"Status": ["Upcoming", "Active", "Completed", "Cancelled"]}

    def open_add_dialog(self):
        self._open_form("Add Program", FIELDS,
                        on_submit=lambda d: db.insert_record(self.TABLE, d))

    def open_edit_dialog(self):
        if not self.selected_id:
            from tkinter import messagebox
            messagebox.showwarning("No Selection", "Select a record to edit.")
            return
        rows = db.fetch_all(self.TABLE)
        prefill = next((r for r in rows if r["id"] == self.selected_id), None)
        self._open_form("Edit Program", FIELDS, prefill=prefill,
                        on_submit=lambda d: db.update_record(self.TABLE, self.selected_id, d))
