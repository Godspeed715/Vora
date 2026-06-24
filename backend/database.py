"""
Database access layer — all SQL queries against the SQLite campus_hair_booking.db.
"""

import sqlite3
import hashlib
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "campus_hair_booking.db")


def get_db():
    """Return a connection with row_factory set to sqlite3.Row for dict-like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def row_to_dict(row):
    """Convert a sqlite3.Row to a plain dict."""
    if row is None:
        return None
    return dict(row)


def rows_to_list(rows):
    """Convert a list of sqlite3.Row to a list of dicts."""
    return [dict(r) for r in rows]


# ─── AUTH ────────────────────────────────────────────────────────────────────


def register_user(name, email, phone, password, role="student",
                  department=None, level=None,
                  shop_name=None, location=None, provider_type=None, bio=None):
    """Register a new user and create the appropriate subtype record."""
    conn = get_db()
    try:
        cur = conn.cursor()
        password_hash = sha256(password)

        cur.execute(
            "INSERT INTO user (name, email, phone, password_hash, role) VALUES (?, ?, ?, ?, ?)",
            (name, email, phone, password_hash, role),
        )
        user_id = cur.lastrowid

        if role == "student":
            cur.execute(
                "INSERT INTO student (user_id, department, level) VALUES (?, ?, ?)",
                (user_id, department or "Undeclared", level or 100),
            )

        elif role == "provider":
            cur.execute(
                "INSERT INTO provider (user_id, shop_name, location, reg_status, type, bio) VALUES (?, ?, ?, ?, ?, ?)",
                (user_id, shop_name or f"{name}'s Studio", location or "Campus", "pending",
                 provider_type or "barber", bio or "New provider on campus."),
            )
            provider_id = cur.lastrowid

            # Create default availability (Mon–Sat 8AM–8PM)
            days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
            for day in days:
                cur.execute(
                    "INSERT INTO availability (provider_id, day_of_week, start_time, end_time, is_blocked) VALUES (?, ?, ?, ?, ?)",
                    (provider_id, day, "08:00", "20:00", 0),
                )
            cur.execute(
                "INSERT INTO availability (provider_id, day_of_week, start_time, end_time, is_blocked) VALUES (?, ?, ?, ?, ?)",
                (provider_id, "Sunday", "08:00", "20:00", 1),
            )

        conn.commit()

        user = row_to_dict(
            cur.execute("SELECT user_id, name, email, phone, role, created_at FROM user WHERE user_id = ?",
                        (user_id,)).fetchone()
        )

        # Add subtype-specific fields
        if role == "student":
            student = row_to_dict(
                cur.execute("SELECT student_id, department, level FROM student WHERE user_id = ?",
                            (user_id,)).fetchone()
            )
            user.update(student)
        elif role == "provider":
            provider = row_to_dict(
                cur.execute("SELECT provider_id, shop_name, location, type, bio FROM provider WHERE user_id = ?",
                            (user_id,)).fetchone()
            )
            user.update(provider)

        return user

    except sqlite3.IntegrityError as e:
        conn.rollback()
        if "UNIQUE constraint" in str(e) and "email" in str(e):
            raise ValueError("An account with this email already exists.")
        raise
    finally:
        conn.close()


def login_user(email, password):
    """Authenticate a user by email and password. Returns user dict or None."""
    conn = get_db()
    try:
        password_hash = sha256(password)
        row = conn.execute(
            "SELECT user_id, name, email, phone, role, created_at FROM user WHERE email = ? AND password_hash = ?",
            (email.lower().strip(), password_hash),
        ).fetchone()

        if row is None:
            return None

        user = row_to_dict(row)

        # Add subtype-specific fields
        if user["role"] == "student":
            student = row_to_dict(
                conn.execute("SELECT student_id, department, level FROM student WHERE user_id = ?",
                             (user["user_id"],)).fetchone()
            )
            if student:
                user.update(student)
        elif user["role"] == "provider":
            provider = row_to_dict(
                conn.execute("SELECT provider_id, shop_name, location, type, bio FROM provider WHERE user_id = ?",
                             (user["user_id"],)).fetchone()
            )
            if provider:
                user.update(provider)

        return user
    finally:
        conn.close()


# ─── PROVIDERS ───────────────────────────────────────────────────────────────


def get_providers(provider_type=None):
    """
    Get all registered providers with their avg rating, review count,
    and primary service name. Optionally filter by type (barber/hairdresser).
    """
    conn = get_db()
    try:
        query = """
            SELECT 
                p.provider_id,
                p.user_id,
                u.name,
                p.shop_name,
                p.location,
                p.type,
                p.bio,
                p.reg_status,
                p.yrs_campus,
                COALESCE(ROUND(AVG(r.rating), 1), 0) AS rating,
                COUNT(DISTINCT r.review_id) AS reviews
            FROM provider p
            JOIN user u ON p.user_id = u.user_id
            LEFT JOIN review r ON p.provider_id = r.provider_id
            WHERE p.reg_status = 'registered'
        """
        params = []
        if provider_type:
            query += " AND p.type = ?"
            params.append(provider_type)

        query += " GROUP BY p.provider_id ORDER BY rating DESC, reviews DESC"

        rows = conn.execute(query, params).fetchall()
        providers = []
        for row in rows:
            p = dict(row)
            # Get services for this provider
            services = rows_to_list(
                conn.execute(
                    "SELECT service_id, name, price FROM service WHERE provider_id = ?",
                    (p["provider_id"],),
                ).fetchall()
            )
            p["services"] = services
            # Pick primary service name as specialty
            p["specialty"] = services[0]["name"] if services else p["shop_name"]

            # Check if available today
            import datetime
            today = datetime.datetime.now().strftime("%A")
            avail = conn.execute(
                "SELECT slot_id FROM availability WHERE provider_id = ? AND day_of_week = ? AND is_blocked = 0",
                (p["provider_id"], today),
            ).fetchone()
            p["available"] = avail is not None

            providers.append(p)

        return providers
    finally:
        conn.close()


def get_provider_by_id(provider_id):
    """Get a single provider with full details."""
    conn = get_db()
    try:
        row = conn.execute("""
            SELECT 
                p.provider_id,
                p.user_id,
                u.name,
                p.shop_name,
                p.location,
                p.type,
                p.bio,
                p.reg_status,
                p.yrs_campus,
                COALESCE(ROUND(AVG(r.rating), 1), 0) AS rating,
                COUNT(DISTINCT r.review_id) AS reviews
            FROM provider p
            JOIN user u ON p.user_id = u.user_id
            LEFT JOIN review r ON p.provider_id = r.provider_id
            WHERE p.provider_id = ?
            GROUP BY p.provider_id
        """, (provider_id,)).fetchone()

        if row is None:
            return None

        p = dict(row)

        # Services
        p["services"] = rows_to_list(
            conn.execute(
                "SELECT service_id, name, price FROM service WHERE provider_id = ?",
                (provider_id,),
            ).fetchall()
        )
        p["specialty"] = p["services"][0]["name"] if p["services"] else p["shop_name"]

        # Availability check
        import datetime
        today = datetime.datetime.now().strftime("%A")
        avail = conn.execute(
            "SELECT slot_id FROM availability WHERE provider_id = ? AND day_of_week = ? AND is_blocked = 0",
            (provider_id, today),
        ).fetchone()
        p["available"] = avail is not None

        return p
    finally:
        conn.close()


def get_provider_availability(provider_id):
    """Get all availability slots for a provider, grouped by day."""
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT slot_id, day_of_week, start_time, end_time, is_blocked FROM availability WHERE provider_id = ? ORDER BY CASE day_of_week WHEN 'Monday' THEN 1 WHEN 'Tuesday' THEN 2 WHEN 'Wednesday' THEN 3 WHEN 'Thursday' THEN 4 WHEN 'Friday' THEN 5 WHEN 'Saturday' THEN 6 WHEN 'Sunday' THEN 7 END",
            (provider_id,),
        ).fetchall()
        return rows_to_list(rows)
    finally:
        conn.close()


def get_provider_booked_slots(provider_id):
    """Get a list of datetime strings for booked (confirmed/pending) appointments."""
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT scheduled_at FROM appointment WHERE provider_id = ? AND status IN ('confirmed', 'pending')",
            (provider_id,)
        ).fetchall()
        return [r["scheduled_at"] for r in rows]
    finally:
        conn.close()


def get_provider_services(provider_id):
    """Get all services offered by a provider."""
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT service_id, name, price FROM service WHERE provider_id = ?",
            (provider_id,),
        ).fetchall()
        return rows_to_list(rows)
    finally:
        conn.close()


def get_provider_reviews(provider_id):
    """Get all reviews for a provider with student names."""
    conn = get_db()
    try:
        rows = conn.execute("""
            SELECT r.review_id, r.rating, r.comment, r.created_at,
                   u.name AS student_name
            FROM review r
            JOIN student s ON r.student_id = s.student_id
            JOIN user u ON s.user_id = u.user_id
            WHERE r.provider_id = ?
            ORDER BY r.created_at DESC
        """, (provider_id,)).fetchall()
        return rows_to_list(rows)
    finally:
        conn.close()


# ─── APPOINTMENTS ────────────────────────────────────────────────────────────


def get_appointments_for_student(student_id):
    """Get all appointments for a student with provider name and service info."""
    conn = get_db()
    try:
        rows = conn.execute("""
            SELECT 
                a.appointment_id,
                a.provider_id,
                u.name AS provider_name,
                p.shop_name,
                s.name AS service,
                s.price,
                a.scheduled_at,
                a.status,
                a.created_at
            FROM appointment a
            JOIN provider p ON a.provider_id = p.provider_id
            JOIN user u ON p.user_id = u.user_id
            JOIN service s ON a.service_id = s.service_id
            WHERE a.student_id = ?
            ORDER BY a.scheduled_at DESC
        """, (student_id,)).fetchall()
        return rows_to_list(rows)
    finally:
        conn.close()


def get_appointments_for_provider(provider_id):
    """Get all appointments for a provider with student name and service info."""
    conn = get_db()
    try:
        rows = conn.execute("""
            SELECT 
                a.appointment_id,
                a.student_id,
                u.name AS student_name,
                s.name AS service,
                s.price,
                a.scheduled_at,
                a.status,
                a.created_at
            FROM appointment a
            JOIN student st ON a.student_id = st.student_id
            JOIN user u ON st.user_id = u.user_id
            JOIN service s ON a.service_id = s.service_id
            WHERE a.provider_id = ?
            ORDER BY a.scheduled_at DESC
        """, (provider_id,)).fetchall()
        return rows_to_list(rows)
    finally:
        conn.close()


def create_appointment(student_id, provider_id, service_id, slot_id, scheduled_at):
    """Create a new appointment and return it."""
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO appointment (student_id, provider_id, service_id, slot_id, status, scheduled_at) VALUES (?, ?, ?, ?, 'confirmed', ?)",
            (student_id, provider_id, service_id, slot_id, scheduled_at),
        )
        appointment_id = cur.lastrowid

        # Create notification
        cur.execute("""
            INSERT INTO notification (student_id, appointment_id, type, message)
            VALUES (?, ?, 'confirmation', ?)
        """, (
            student_id, appointment_id,
            f"Your appointment has been confirmed for {scheduled_at}.",
        ))

        conn.commit()

        # Fetch and return the created appointment
        row = conn.execute("""
            SELECT 
                a.appointment_id, a.provider_id,
                u.name AS provider_name, p.shop_name,
                s.name AS service, s.price,
                a.scheduled_at, a.status, a.created_at
            FROM appointment a
            JOIN provider p ON a.provider_id = p.provider_id
            JOIN user u ON p.user_id = u.user_id
            JOIN service s ON a.service_id = s.service_id
            WHERE a.appointment_id = ?
        """, (appointment_id,)).fetchone()

        return row_to_dict(row)
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def update_appointment_status(appointment_id, status):
    """Update the status of an appointment (cancel, complete, etc.)."""
    conn = get_db()
    try:
        conn.execute(
            "UPDATE appointment SET status = ? WHERE appointment_id = ?",
            (status, appointment_id),
        )

        # Get student_id for notification
        row = conn.execute(
            "SELECT student_id FROM appointment WHERE appointment_id = ?",
            (appointment_id,),
        ).fetchone()

        if row:
            notif_type = "cancellation" if status == "cancelled" else "confirmation"
            conn.execute(
                "INSERT INTO notification (student_id, appointment_id, type, message) VALUES (?, ?, ?, ?)",
                (row["student_id"], appointment_id, notif_type,
                 f"Your appointment has been {status}."),
            )

        conn.commit()
        return True
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def reschedule_appointment(appointment_id, new_scheduled_at):
    """Reschedule an appointment to a new date/time."""
    conn = get_db()
    try:
        conn.execute(
            "UPDATE appointment SET scheduled_at = ?, status = 'confirmed' WHERE appointment_id = ?",
            (new_scheduled_at, appointment_id),
        )

        row = conn.execute(
            "SELECT student_id FROM appointment WHERE appointment_id = ?",
            (appointment_id,),
        ).fetchone()

        if row:
            conn.execute(
                "INSERT INTO notification (student_id, appointment_id, type, message) VALUES (?, ?, 'rescheduled', ?)",
                (row["student_id"], appointment_id,
                 f"Your appointment has been rescheduled to {new_scheduled_at}."),
            )

        conn.commit()
        return True
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# ─── NOTIFICATIONS ───────────────────────────────────────────────────────────


def get_notifications(student_id):
    """Get all notifications for a student."""
    conn = get_db()
    try:
        rows = conn.execute("""
            SELECT notification_id, student_id, appointment_id, type, message, is_read, sent_at
            FROM notification
            WHERE student_id = ?
            ORDER BY sent_at DESC
        """, (student_id,)).fetchall()
        return rows_to_list(rows)
    finally:
        conn.close()


def mark_notification_read(notification_id):
    """Mark a notification as read."""
    conn = get_db()
    try:
        conn.execute(
            "UPDATE notification SET is_read = 1 WHERE notification_id = ?",
            (notification_id,),
        )
        conn.commit()
    finally:
        conn.close()


# ─── ADMIN ───────────────────────────────────────────────────────────────────


def get_admin_stats():
    """Get aggregate stats for the admin dashboard."""
    conn = get_db()
    try:
        total_students = conn.execute("SELECT COUNT(*) FROM student").fetchone()[0]
        active_providers = conn.execute(
            "SELECT COUNT(*) FROM provider WHERE reg_status = 'registered'"
        ).fetchone()[0]
        total_appointments = conn.execute("SELECT COUNT(*) FROM appointment").fetchone()[0]

        import datetime
        today = datetime.date.today().isoformat()
        today_bookings = conn.execute(
            "SELECT COUNT(*) FROM appointment WHERE DATE(scheduled_at) = ?",
            (today,),
        ).fetchone()[0]

        pending_providers = rows_to_list(conn.execute("""
            SELECT p.provider_id, u.name, p.shop_name, p.type, p.created_at
            FROM provider p
            JOIN user u ON p.user_id = u.user_id
            WHERE p.reg_status = 'pending'
        """).fetchall())

        return {
            "total_students": total_students,
            "active_providers": active_providers,
            "total_appointments": total_appointments,
            "today_bookings": today_bookings,
            "pending_providers": pending_providers,
        }
    finally:
        conn.close()


def approve_provider(provider_id):
    """Approve a pending provider."""
    conn = get_db()
    try:
        conn.execute(
            "UPDATE provider SET reg_status = 'registered' WHERE provider_id = ?",
            (provider_id,),
        )
        conn.commit()
    finally:
        conn.close()


def reject_provider(provider_id):
    """Reject a pending provider (set to unregistered)."""
    conn = get_db()
    try:
        conn.execute(
            "UPDATE provider SET reg_status = 'unregistered' WHERE provider_id = ?",
            (provider_id,),
        )
        conn.commit()
    finally:
        conn.close()


def get_provider_dashboard_stats(provider_id):
    """Get stats for a provider's dashboard."""
    conn = get_db()
    try:
        import datetime
        today = datetime.date.today().isoformat()

        today_bookings = conn.execute(
            "SELECT COUNT(*) FROM appointment WHERE provider_id = ? AND DATE(scheduled_at) = ?",
            (provider_id, today),
        ).fetchone()[0]

        pending_requests = conn.execute(
            "SELECT COUNT(*) FROM appointment WHERE provider_id = ? AND status = 'pending'",
            (provider_id,),
        ).fetchone()[0]

        available_slots = conn.execute(
            "SELECT COUNT(*) FROM availability WHERE provider_id = ? AND is_blocked = 0",
            (provider_id,),
        ).fetchone()[0]

        cancellations = conn.execute(
            "SELECT COUNT(*) FROM appointment WHERE provider_id = ? AND status = 'cancelled' AND DATE(scheduled_at) = ?",
            (provider_id, today),
        ).fetchone()[0]

        # Today's timeline
        timeline = rows_to_list(conn.execute("""
            SELECT 
                a.appointment_id,
                u.name AS student_name,
                s.name AS service,
                a.scheduled_at,
                a.status
            FROM appointment a
            JOIN student st ON a.student_id = st.student_id
            JOIN user u ON st.user_id = u.user_id
            JOIN service s ON a.service_id = s.service_id
            WHERE a.provider_id = ? AND DATE(a.scheduled_at) = ?
            ORDER BY a.scheduled_at ASC
        """, (provider_id, today)).fetchall())

        return {
            "today_bookings": today_bookings,
            "pending_requests": pending_requests,
            "available_slots": available_slots,
            "cancellations": cancellations,
            "timeline": timeline,
        }
    finally:
        conn.close()
