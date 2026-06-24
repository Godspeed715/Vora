"""
Initialise the campus_hair_booking SQLite database.

Run once:
    python init_db.py

Creates  campus_hair_booking.db  in the same directory with all 10 tables
and sample seed data matching the original MySQL schema.
"""

import sqlite3
import hashlib
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "campus_hair_booking.db")


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


DDL = """
-- =============================================================
-- TABLE 1: USER
-- =============================================================
CREATE TABLE IF NOT EXISTS user (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL,
    email         TEXT    NOT NULL UNIQUE,
    phone         TEXT    NOT NULL,
    password_hash TEXT    NOT NULL,
    role          TEXT    NOT NULL DEFAULT 'student',   -- student | provider | admin
    created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- =============================================================
-- TABLE 2: STUDENT
-- =============================================================
CREATE TABLE IF NOT EXISTS student (
    student_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL UNIQUE,
    department  TEXT    NOT NULL,
    level       INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES user(user_id) ON DELETE CASCADE ON UPDATE CASCADE
);

-- =============================================================
-- TABLE 3: PROVIDER
-- =============================================================
CREATE TABLE IF NOT EXISTS provider (
    provider_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL UNIQUE,
    shop_name   TEXT    NOT NULL,
    location    TEXT    NOT NULL,
    reg_status  TEXT    NOT NULL DEFAULT 'pending',   -- registered | pending | unregistered
    yrs_campus  REAL    NOT NULL DEFAULT 0.0,
    type        TEXT    NOT NULL DEFAULT 'barber',    -- barber | hairdresser
    bio         TEXT    NOT NULL DEFAULT '',
    FOREIGN KEY (user_id) REFERENCES user(user_id) ON DELETE CASCADE ON UPDATE CASCADE
);

-- =============================================================
-- TABLE 4: ADMIN_OFFICER
-- =============================================================
CREATE TABLE IF NOT EXISTS admin_officer (
    admin_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id   INTEGER NOT NULL UNIQUE,
    staff_id  TEXT    NOT NULL UNIQUE,
    dept      TEXT    NOT NULL,
    FOREIGN KEY (user_id) REFERENCES user(user_id) ON DELETE CASCADE ON UPDATE CASCADE
);

-- =============================================================
-- TABLE 5: SERVICE
-- =============================================================
CREATE TABLE IF NOT EXISTS service (
    service_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    provider_id INTEGER NOT NULL,
    name        TEXT    NOT NULL,
    price       REAL    NOT NULL,
    FOREIGN KEY (provider_id) REFERENCES provider(provider_id) ON DELETE CASCADE ON UPDATE CASCADE
);

-- =============================================================
-- TABLE 6: AVAILABILITY
-- =============================================================
CREATE TABLE IF NOT EXISTS availability (
    slot_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    provider_id INTEGER NOT NULL,
    day_of_week TEXT    NOT NULL,   -- Monday|Tuesday|...|Sunday
    start_time  TEXT    NOT NULL,
    end_time    TEXT    NOT NULL,
    is_blocked  INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (provider_id) REFERENCES provider(provider_id) ON DELETE CASCADE ON UPDATE CASCADE
);

-- =============================================================
-- TABLE 7: APPOINTMENT
-- =============================================================
CREATE TABLE IF NOT EXISTS appointment (
    appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id     INTEGER NOT NULL,
    provider_id    INTEGER NOT NULL,
    service_id     INTEGER NOT NULL,
    slot_id        INTEGER NOT NULL,
    status         TEXT    NOT NULL DEFAULT 'pending',   -- pending|confirmed|completed|cancelled|no_show
    scheduled_at   TEXT    NOT NULL,
    created_at     TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (student_id)  REFERENCES student(student_id),
    FOREIGN KEY (provider_id) REFERENCES provider(provider_id),
    FOREIGN KEY (service_id)  REFERENCES service(service_id),
    FOREIGN KEY (slot_id)     REFERENCES availability(slot_id)
);

-- =============================================================
-- TABLE 8: PAYMENT
-- =============================================================
CREATE TABLE IF NOT EXISTS payment (
    payment_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    appointment_id INTEGER NOT NULL UNIQUE,
    amount         REAL    NOT NULL,
    method         TEXT    NOT NULL,   -- cash|in_app|transfer
    status         TEXT    NOT NULL DEFAULT 'pending',   -- pending|paid|refunded|failed
    paid_at        TEXT,
    FOREIGN KEY (appointment_id) REFERENCES appointment(appointment_id) ON DELETE CASCADE ON UPDATE CASCADE
);

-- =============================================================
-- TABLE 9: REVIEW
-- =============================================================
CREATE TABLE IF NOT EXISTS review (
    review_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    appointment_id INTEGER NOT NULL UNIQUE,
    student_id     INTEGER NOT NULL,
    provider_id    INTEGER NOT NULL,
    rating         INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment        TEXT,
    created_at     TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (appointment_id) REFERENCES appointment(appointment_id) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (student_id)     REFERENCES student(student_id) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (provider_id)    REFERENCES provider(provider_id) ON DELETE CASCADE ON UPDATE CASCADE
);

-- =============================================================
-- TABLE 10: NOTIFICATION
-- =============================================================
CREATE TABLE IF NOT EXISTS notification (
    notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id      INTEGER NOT NULL,
    appointment_id  INTEGER NOT NULL,
    type            TEXT    NOT NULL,   -- confirmation|cancellation|reminder|rescheduled|delay
    message         TEXT    NOT NULL,
    is_read         INTEGER NOT NULL DEFAULT 0,
    sent_at         TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (student_id)     REFERENCES student(student_id) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (appointment_id) REFERENCES appointment(appointment_id) ON DELETE CASCADE ON UPDATE CASCADE
);

-- =============================================================
-- INDEXES
-- =============================================================
CREATE INDEX IF NOT EXISTS idx_service_provider     ON service(provider_id);
CREATE INDEX IF NOT EXISTS idx_avail_provider_day   ON availability(provider_id, day_of_week);
CREATE INDEX IF NOT EXISTS idx_appt_student         ON appointment(student_id);
CREATE INDEX IF NOT EXISTS idx_appt_provider        ON appointment(provider_id);
CREATE INDEX IF NOT EXISTS idx_appt_scheduled       ON appointment(scheduled_at);
CREATE INDEX IF NOT EXISTS idx_appt_status          ON appointment(status);
CREATE INDEX IF NOT EXISTS idx_review_provider      ON review(provider_id);
CREATE INDEX IF NOT EXISTS idx_notif_student_read   ON notification(student_id, is_read);
"""


def seed_data(conn):
    """Insert sample data for development and testing."""
    cur = conn.cursor()

    # ── Users ────────────────────────────────────────────────
    users = [
        # (name, email, phone, password_hash, role)
        ("Aunty Yinka",      "yinka@campus.edu",    "08037272589", sha256("pass123"),   "provider"),
        ("Temiloluwa Oni",   "temi@campus.edu",     "08011111111", sha256("pass456"),   "student"),
        ("Abisola Adeko",    "abisola@campus.edu",  "08022222222", sha256("pass789"),   "student"),
        ("Admin Officer",    "admin@campus.edu",    "08099999999", sha256("adminpass"), "admin"),
        ("Marcus Johnson",   "marcus@campus.edu",   "08033333333", sha256("pass123"),   "provider"),
        ("Devon Clarke",     "devon@campus.edu",    "08044444444", sha256("pass123"),   "provider"),
        ("Kofi Mensah",      "kofi@campus.edu",     "08055555555", sha256("pass123"),   "provider"),
        ("Amara Diallo",     "amara@campus.edu",    "08066666666", sha256("pass123"),   "provider"),
        ("Jade Williams",    "jade@campus.edu",     "08077777777", sha256("pass123"),   "provider"),
        ("Chidi Okonkwo",    "chidi@campus.edu",    "08088888888", sha256("pass456"),   "student"),
        ("Fatima Bello",     "fatima@campus.edu",   "08012345678", sha256("pass456"),   "student"),
    ]
    cur.executemany(
        "INSERT INTO user (name, email, phone, password_hash, role) VALUES (?, ?, ?, ?, ?)",
        users,
    )

    # ── Providers ────────────────────────────────────────────
    providers = [
        # (user_id, shop_name, location, reg_status, yrs_campus, type, bio)
        (1, "Yinka Hair Studio",   "Campus Block C, Female Hostel Junction", "registered", 1.5,
         "hairdresser", "Campus queen of braids, relaxers, and all hairstyles. Fast, neat, and affordable."),
        (5, "Marcus Cuts",         "Male Hostel Block A, Room 12",          "registered", 3.0,
         "barber", "Specializing in clean fades and sharp lineups. Student barber with 3 years of experience on campus."),
        (6, "Devon's Barbershop",  "SUB Building, Ground Floor",           "registered", 2.0,
         "barber", "Precision skin fades and beard trims. Book a slot and leave looking fresh."),
        (7, "Kofi Styles",         "Campus Gate Area, Shop 5",             "registered", 1.0,
         "barber", "Expert in twists, locs, and traditional African styles. Patience and precision in every session."),
        (8, "Amara Natural Hair",  "Female Hostel Block B, Room 45",       "registered", 2.5,
         "hairdresser", "Passionate about natural hair care, twists, and protective styles for all textures."),
        (9, "Jade Glam Studio",    "Campus Plaza, Suite 3",                "pending",    0.5,
         "hairdresser", "Professional wig installs, weave applications, and sew-ins. DM for custom quotes."),
    ]
    cur.executemany(
        "INSERT INTO provider (user_id, shop_name, location, reg_status, yrs_campus, type, bio) VALUES (?, ?, ?, ?, ?, ?, ?)",
        providers,
    )

    # ── Students ─────────────────────────────────────────────
    students = [
        (2,  "Management Information Systems", 200),
        (3,  "Business Administration",        400),
        (10, "Computer Science",               300),
        (11, "Accounting",                     100),
    ]
    cur.executemany(
        "INSERT INTO student (user_id, department, level) VALUES (?, ?, ?)",
        students,
    )

    # ── Admin ────────────────────────────────────────────────
    cur.execute(
        "INSERT INTO admin_officer (user_id, staff_id, dept) VALUES (?, ?, ?)",
        (4, "STF-001", "Student Affairs"),
    )

    # ── Services ─────────────────────────────────────────────
    services = [
        # Provider 1 – Yinka (hairdresser)
        (1, "Braiding",       3500.00),
        (1, "Hair Washing",   1500.00),
        (1, "Relaxer",        2500.00),
        (1, "Weave-on",       5000.00),
        (1, "Natural Styles", 2000.00),
        # Provider 2 – Marcus (barber)
        (2, "Skin Fade",      2000.00),
        (2, "Classic Cut",    1500.00),
        (2, "Lineup",         1000.00),
        (2, "Beard Trim",      800.00),
        # Provider 3 – Devon (barber)
        (3, "Skin Fade",      2500.00),
        (3, "Low Cut",        1500.00),
        (3, "Beard Trim",     1000.00),
        # Provider 4 – Kofi (barber)
        (4, "Twists",         3000.00),
        (4, "Dreadlocks",     5000.00),
        (4, "Classic Cut",    1500.00),
        # Provider 5 – Amara (hairdresser)
        (5, "Natural Twists",   2500.00),
        (5, "Protective Style", 3000.00),
        (5, "Hair Treatment",   2000.00),
        # Provider 6 – Jade (hairdresser)
        (6, "Wig Install",    4000.00),
        (6, "Weave Sew-in",   5500.00),
        (6, "Lace Frontal",   6000.00),
    ]
    cur.executemany(
        "INSERT INTO service (provider_id, name, price) VALUES (?, ?, ?)",
        services,
    )

    # ── Availability (all providers, Mon–Sat 8AM–8PM, Sun off) ──
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    for pid in range(1, 7):
        for day in days:
            cur.execute(
                "INSERT INTO availability (provider_id, day_of_week, start_time, end_time, is_blocked) VALUES (?, ?, ?, ?, ?)",
                (pid, day, "08:00", "20:00", 0),
            )
        # Sunday blocked
        cur.execute(
            "INSERT INTO availability (provider_id, day_of_week, start_time, end_time, is_blocked) VALUES (?, ?, ?, ?, ?)",
            (pid, "Sunday", "08:00", "20:00", 1),
        )

    # ── Appointments ─────────────────────────────────────────
    appointments = [
        # (student_id, provider_id, service_id, slot_id, status, scheduled_at)
        (1, 1, 1, 1,  "confirmed",  "2025-06-20 10:00:00"),
        (1, 2, 6, 8,  "completed",  "2025-06-18 14:00:00"),
        (2, 1, 4, 1,  "confirmed",  "2025-06-22 11:00:00"),
        (2, 3, 10, 15, "pending",   "2025-06-25 09:00:00"),
        (3, 4, 13, 22, "confirmed", "2025-06-24 15:00:00"),
        (3, 5, 17, 29, "completed", "2025-06-15 10:00:00"),
        (4, 2, 7, 8,  "cancelled",  "2025-06-19 16:00:00"),
    ]
    cur.executemany(
        "INSERT INTO appointment (student_id, provider_id, service_id, slot_id, status, scheduled_at) VALUES (?, ?, ?, ?, ?, ?)",
        appointments,
    )

    # ── Payments ─────────────────────────────────────────────
    payments = [
        (1, 3500.00, "in_app",   "paid",    "2025-06-20 10:05:00"),
        (2, 2000.00, "cash",     "paid",    "2025-06-18 14:30:00"),
        (3, 5000.00, "transfer", "pending", None),
        (6, 2500.00, "in_app",   "paid",    "2025-06-15 10:30:00"),
    ]
    cur.executemany(
        "INSERT INTO payment (appointment_id, amount, method, status, paid_at) VALUES (?, ?, ?, ?, ?)",
        payments,
    )

    # ── Reviews ──────────────────────────────────────────────
    reviews = [
        (1, 1, 1, 5, "Excellent braiding! Very neat and quick."),
        (2, 1, 2, 4, "Great fade, Marcus is skilled. Bit of a wait though."),
        (6, 3, 5, 5, "Amara really knows natural hair. Loved my twists!"),
    ]
    cur.executemany(
        "INSERT INTO review (appointment_id, student_id, provider_id, rating, comment) VALUES (?, ?, ?, ?, ?)",
        reviews,
    )

    # ── Notifications ────────────────────────────────────────
    notifications = [
        (1, 1, "confirmation", "Your appointment with Yinka Hair Studio on June 20 at 10:00 AM is confirmed."),
        (1, 2, "confirmation", "Your appointment with Marcus Cuts on June 18 at 2:00 PM is confirmed."),
        (2, 3, "confirmation", "Your appointment with Yinka Hair Studio on June 22 at 11:00 AM is confirmed."),
        (2, 4, "reminder",     "Reminder: You have an appointment with Devon's Barbershop on June 25 at 9:00 AM."),
        (3, 5, "confirmation", "Your appointment with Kofi Styles on June 24 at 3:00 PM is confirmed."),
    ]
    cur.executemany(
        "INSERT INTO notification (student_id, appointment_id, type, message) VALUES (?, ?, ?, ?)",
        notifications,
    )

    conn.commit()


def main():
    # Remove old DB if it exists
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"Removed old database: {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    print("Creating tables...")
    conn.executescript(DDL)

    print("Seeding data...")
    seed_data(conn)

    # Verify
    cur = conn.cursor()
    tables = cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
    print(f"\nCreated {len(tables)} tables:")
    for (t,) in tables:
        count = cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"  {t:20s} — {count} rows")

    conn.close()
    print(f"\n[OK] Database created at: {DB_PATH}")


if __name__ == "__main__":
    main()
