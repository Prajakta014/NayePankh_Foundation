"""
Database manager for NayePankh Foundation
Uses SQLite for local persistent storage
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "nayepankh.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_db():
    conn = get_connection()
    cur = conn.cursor()

    # Volunteers table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS volunteers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            city TEXT,
            skills TEXT,
            joined_date TEXT DEFAULT CURRENT_DATE,
            status TEXT DEFAULT 'Active'
        )
    """)

    # Donations table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS donations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            donor_name TEXT NOT NULL,
            amount REAL NOT NULL,
            purpose TEXT,
            date TEXT DEFAULT CURRENT_DATE,
            payment_mode TEXT DEFAULT 'Online',
            notes TEXT
        )
    """)

    # Programs table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS programs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            location TEXT,
            start_date TEXT,
            end_date TEXT,
            beneficiaries INTEGER DEFAULT 0,
            status TEXT DEFAULT 'Upcoming'
        )
    """)

    # Beneficiaries table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS beneficiaries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            city TEXT,
            program TEXT,
            support_type TEXT,
            date_enrolled TEXT DEFAULT CURRENT_DATE,
            notes TEXT
        )
    """)

    conn.commit()
    conn.close()
    _seed_sample_data()


def _seed_sample_data():
    conn = get_connection()
    cur = conn.cursor()

    # Only seed if empty
    cur.execute("SELECT COUNT(*) FROM volunteers")
    if cur.fetchone()[0] > 0:
        conn.close()
        return

    volunteers = [
        ("Aarav Sharma", "aarav@example.com", "9876543210", "Delhi", "Teaching, Mentoring"),
        ("Priya Mehta", "priya@example.com", "9123456780", "Mumbai", "Healthcare, Counseling"),
        ("Rohit Verma", "rohit@example.com", "9988776655", "Pune", "IT, Web Design"),
        ("Sneha Joshi", "sneha@example.com", "9011223344", "Jaipur", "Event Management"),
        ("Amit Patel", "amit@example.com", "9765432109", "Ahmedabad", "Teaching, Sports"),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO volunteers (name, email, phone, city, skills) VALUES (?,?,?,?,?)",
        volunteers
    )

    donations = [
        ("Ramesh Gupta", 5000.0, "Education", "2024-01-15", "Online", "For school supplies"),
        ("Anita Desai", 10000.0, "Healthcare", "2024-02-20", "Bank Transfer", "Medical camp"),
        ("Tech Corp India", 25000.0, "General", "2024-03-10", "Cheque", "CSR donation"),
        ("Meera Krishnan", 2500.0, "Food Drive", "2024-04-05", "Online", ""),
        ("Suresh Nair", 7500.0, "Scholarship", "2024-05-18", "UPI", "Student sponsorship"),
    ]
    cur.executemany(
        "INSERT INTO donations (donor_name, amount, purpose, date, payment_mode, notes) VALUES (?,?,?,?,?,?)",
        donations
    )

    programs = [
        ("Shiksha Abhiyan", "Free education for underprivileged children", "Delhi", "2024-01-01", "2024-06-30", 120, "Active"),
        ("Swasthya Camp", "Free medical checkup and medicines", "Mumbai", "2024-03-15", "2024-03-20", 350, "Completed"),
        ("Khushi Utsav", "Annual cultural fest for kids", "Pune", "2024-12-01", "2024-12-03", 200, "Upcoming"),
        ("Nutrition Drive", "Mid-day meal program", "Jaipur", "2024-02-01", "2024-07-31", 500, "Active"),
    ]
    cur.executemany(
        "INSERT INTO programs (title, description, location, start_date, end_date, beneficiaries, status) VALUES (?,?,?,?,?,?,?)",
        programs
    )

    beneficiaries = [
        ("Ravi Kumar", 10, "Male", "Delhi", "Shiksha Abhiyan", "Education", "2024-01-05", ""),
        ("Sunita Devi", 35, "Female", "Mumbai", "Swasthya Camp", "Healthcare", "2024-03-15", "Diabetic patient"),
        ("Pooja Singh", 8, "Female", "Jaipur", "Nutrition Drive", "Food", "2024-02-05", ""),
        ("Mohan Lal", 12, "Male", "Delhi", "Shiksha Abhiyan", "Education", "2024-01-10", ""),
        ("Geeta Bai", 55, "Female", "Mumbai", "Swasthya Camp", "Healthcare", "2024-03-16", "BP patient"),
    ]
    cur.executemany(
        "INSERT INTO beneficiaries (name, age, gender, city, program, support_type, date_enrolled, notes) VALUES (?,?,?,?,?,?,?,?)",
        beneficiaries
    )

    conn.commit()
    conn.close()


# ── CRUD helpers ──────────────────────────────────────────────────────────────

def fetch_all(table, search="", filters=None):
    conn = get_connection()
    cur = conn.cursor()
    query = f"SELECT * FROM {table} WHERE 1=1"
    params = []
    if search:
        col_map = {
            "volunteers": ["name", "email", "city", "skills"],
            "donations": ["donor_name", "purpose", "payment_mode"],
            "programs": ["title", "location", "status"],
            "beneficiaries": ["name", "city", "program", "support_type"],
        }
        cols = col_map.get(table, [])
        if cols:
            clauses = " OR ".join([f"{c} LIKE ?" for c in cols])
            query += f" AND ({clauses})"
            params.extend([f"%{search}%"] * len(cols))
    if filters:
        for key, val in filters.items():
            if val and val != "All":
                query += f" AND {key} = ?"
                params.append(val)
    cur.execute(query, params)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def insert_record(table, data: dict):
    conn = get_connection()
    cur = conn.cursor()
    cols = ", ".join(data.keys())
    placeholders = ", ".join(["?"] * len(data))
    cur.execute(f"INSERT INTO {table} ({cols}) VALUES ({placeholders})", list(data.values()))
    conn.commit()
    conn.close()


def update_record(table, record_id, data: dict):
    conn = get_connection()
    cur = conn.cursor()
    sets = ", ".join([f"{k} = ?" for k in data.keys()])
    cur.execute(f"UPDATE {table} SET {sets} WHERE id = ?", list(data.values()) + [record_id])
    conn.commit()
    conn.close()


def delete_record(table, record_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(f"DELETE FROM {table} WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()


def get_summary_stats():
    conn = get_connection()
    cur = conn.cursor()
    stats = {}
    cur.execute("SELECT COUNT(*) FROM volunteers WHERE status='Active'")
    stats["active_volunteers"] = cur.fetchone()[0]
    cur.execute("SELECT COALESCE(SUM(amount),0) FROM donations")
    stats["total_donations"] = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM programs WHERE status='Active'")
    stats["active_programs"] = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM beneficiaries")
    stats["total_beneficiaries"] = cur.fetchone()[0]
    conn.close()
    return stats
