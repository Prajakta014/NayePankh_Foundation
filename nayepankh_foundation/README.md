# 🕊 NayePankh Foundation — Management System

A Python desktop application to manage volunteers, donations, programs, and beneficiaries for **NayePankh Foundation** — an NGO empowering underprivileged youth.

---

## 🚀 Features

| Feature | Details |
|---|---|
| **Volunteers** | Add, edit, delete, search & filter by status |
| **Donations** | Track donor info, amounts, purpose & payment mode |
| **Programs** | Manage foundation programs with dates & status |
| **Beneficiaries** | Record beneficiary details & support type |
| **Reports** | Summary stats + export any table to CSV |
| **Search & Filter** | Live search + dropdown filters on every tab |
| **Database** | Local SQLite — no internet required |
| **Sample Data** | Pre-loaded demo records on first launch |

---

## 🛠 How to Run

### Requirements
- Python 3.8 or higher
- No additional packages needed (`tkinter` and `sqlite3` are built-in)

### Run the app
```bash
python main.py
```

---

## 📁 Project Structure

```
nayepankh_foundation/
│
├── main.py                  # Entry point
├── requirements.txt
├── README.md
│
├── db/
│   ├── __init__.py
│   └── database.py          # SQLite CRUD helpers + schema
│
├── ui/
│   ├── __init__.py
│   ├── app.py               # Main window + tabs layout
│   ├── base_tab.py          # Reusable tab with table + search + CRUD
│   ├── volunteers.py
│   ├── donations.py
│   ├── programs.py
│   ├── beneficiaries.py
│   └── reports.py           # Summary + CSV export
│
├── data/
│   └── nayepankh.db         # Auto-created on first run
│
└── reports/                 # Folder for saved CSV exports
```

---

## 📊 Database Tables

- **volunteers** — name, email, phone, city, skills, joined_date, status
- **donations** — donor_name, amount, purpose, date, payment_mode, notes
- **programs** — title, description, location, start/end dates, beneficiaries, status
- **beneficiaries** — name, age, gender, city, program, support_type, date_enrolled, notes

---

## 🏷 About NayePankh Foundation

NayePankh Foundation is a youth-led NGO focused on education, healthcare, and holistic development of underprivileged children and communities across India.

> *"Empowering Young Wings"*
