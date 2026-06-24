"""
Campus Hair Booking — Flask REST API.

Serves the React frontend, backed by SQLite.
Run:  python backend.py
"""

from datetime import timedelta
from flask import Flask, jsonify, request
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    get_jwt_identity,
    jwt_required,
    verify_jwt_in_request,
)
from flask_cors import CORS

import database as db

# ─── App setup ───────────────────────────────────────────────────────────────

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False
app.config["JWT_SECRET_KEY"] = "super-secret-passphrase-change-in-production"
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=24)

jwt = JWTManager(app)
CORS(app, supports_credentials=True)


# ─── Helper ──────────────────────────────────────────────────────────────────

def _avatar_url(name, user_id):
    """Generate a deterministic avatar URL from the user's name."""
    slug = name.lower().replace(" ", "")
    return f"https://i.pravatar.cc/150?u={slug}{user_id}"


def _format_provider(p):
    """Add computed frontend fields to a provider dict."""
    p["id"] = str(p["provider_id"])
    p["image"] = _avatar_url(p["name"], p["user_id"])
    p["nextSlot"] = "Today" if p.get("available") else "Tomorrow"
    return p


def _format_appointment(a):
    """Shape an appointment row for the frontend."""
    scheduled = a.get("scheduled_at", "")
    parts = scheduled.split(" ") if scheduled else ["", ""]
    date_part = parts[0] if len(parts) > 0 else ""
    time_part = parts[1] if len(parts) > 1 else ""

    # Format date nicely
    try:
        from datetime import datetime
        dt = datetime.strptime(scheduled, "%Y-%m-%d %H:%M:%S")
        date_part = dt.strftime("%b %d, %Y")
        time_part = dt.strftime("%I:%M %p")
    except Exception:
        pass

    return {
        "id": str(a["appointment_id"]),
        "providerId": str(a["provider_id"]),
        "providerName": a["provider_name"],
        "service": a["service"],
        "date": date_part,
        "time": time_part,
        "status": a["status"],
        "image": _avatar_url(a["provider_name"], a["provider_id"]),
        "price": a.get("price"),
        "shopName": a.get("shop_name", ""),
    }


# ═══════════════════════════════════════════════════════════════════════════════
#  AUTH
# ═══════════════════════════════════════════════════════════════════════════════


@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Missing JSON body"}), 400

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    phone = data.get("phone", "00000000000")
    role = data.get("role", "student")

    if not name or not email or not password:
        return jsonify({"error": "Name, email, and password are required."}), 400

    try:
        user = db.register_user(
            name=name,
            email=email,
            phone=phone,
            password=password,
            role=role,
            department=data.get("department"),
            level=data.get("level"),
            shop_name=data.get("shopName"),
            location=data.get("location"),
            provider_type=data.get("providerType"),
            bio=data.get("bio"),
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 409

    token = create_access_token(identity=str(user["user_id"]))
    user["image"] = _avatar_url(user["name"], user["user_id"])

    return jsonify({"user": user, "token": token}), 201


@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Missing JSON body"}), 400

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user = db.login_user(email, password)
    if user is None:
        return jsonify({"error": "Invalid email or password."}), 401

    token = create_access_token(identity=str(user["user_id"]))
    user["image"] = _avatar_url(user["name"], user["user_id"])

    return jsonify({"user": user, "token": token}), 200


@app.route("/api/auth/session", methods=["GET"])
@jwt_required()
def session():
    user_id = int(get_jwt_identity())
    conn = db.get_db()
    try:
        row = conn.execute(
            "SELECT user_id, name, email, phone, role, created_at FROM user WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        if row is None:
            return jsonify({"error": "User not found"}), 404
        user = dict(row)
        user["image"] = _avatar_url(user["name"], user["user_id"])

        # Add subtype fields
        if user["role"] == "student":
            s = conn.execute("SELECT student_id, department, level FROM student WHERE user_id = ?",
                             (user_id,)).fetchone()
            if s:
                user.update(dict(s))
        elif user["role"] == "provider":
            p = conn.execute("SELECT provider_id, shop_name, location, type, bio FROM provider WHERE user_id = ?",
                             (user_id,)).fetchone()
            if p:
                user.update(dict(p))

        return jsonify({"user": user}), 200
    finally:
        conn.close()


# ═══════════════════════════════════════════════════════════════════════════════
#  PROVIDERS
# ═══════════════════════════════════════════════════════════════════════════════


@app.route("/api/providers", methods=["GET"])
def all_providers():
    provider_type = request.args.get("type")  # ?type=barber or ?type=hairdresser
    providers = db.get_providers(provider_type)
    for p in providers:
        _format_provider(p)
    return jsonify(providers), 200


@app.route("/api/providers/<int:provider_id>", methods=["GET"])
def single_provider(provider_id):
    p = db.get_provider_by_id(provider_id)
    if p is None:
        return jsonify({"error": "Provider not found"}), 404
    _format_provider(p)
    return jsonify(p), 200


@app.route("/api/providers/<int:provider_id>/availability", methods=["GET"])
def provider_availability(provider_id):
    slots = db.get_provider_availability(provider_id)
    return jsonify(slots), 200


@app.route("/api/providers/<int:provider_id>/booked-slots", methods=["GET"])
def provider_booked_slots(provider_id):
    slots = db.get_provider_booked_slots(provider_id)
    return jsonify(slots), 200


@app.route("/api/providers/<int:provider_id>/services", methods=["GET"])
def provider_services(provider_id):
    services = db.get_provider_services(provider_id)
    return jsonify(services), 200


@app.route("/api/providers/<int:provider_id>/reviews", methods=["GET"])
def provider_reviews(provider_id):
    reviews = db.get_provider_reviews(provider_id)
    return jsonify(reviews), 200


# ═══════════════════════════════════════════════════════════════════════════════
#  APPOINTMENTS
# ═══════════════════════════════════════════════════════════════════════════════


@app.route("/api/appointments", methods=["GET"])
@jwt_required()
def get_appointments():
    user_id = int(get_jwt_identity())
    conn = db.get_db()
    try:
        user = conn.execute("SELECT role FROM user WHERE user_id = ?", (user_id,)).fetchone()
        if not user:
            return jsonify({"error": "User not found"}), 404

        if user["role"] == "provider":
            provider = conn.execute("SELECT provider_id FROM provider WHERE user_id = ?", (user_id,)).fetchone()
            if not provider:
                return jsonify([]), 200
            appointments = db.get_appointments_for_provider(provider["provider_id"])
            # Format for frontend
            result = []
            for a in appointments:
                scheduled = a.get("scheduled_at", "")
                try:
                    from datetime import datetime
                    dt = datetime.strptime(scheduled, "%Y-%m-%d %H:%M:%S")
                    date_part = dt.strftime("%b %d, %Y")
                    time_part = dt.strftime("%I:%M %p")
                except Exception:
                    date_part = scheduled
                    time_part = ""

                result.append({
                    "id": str(a["appointment_id"]),
                    "studentName": a["student_name"],
                    "service": a["service"],
                    "date": date_part,
                    "time": time_part,
                    "status": a["status"],
                    "price": a.get("price"),
                })
            return jsonify(result), 200
        else:
            student = conn.execute("SELECT student_id FROM student WHERE user_id = ?", (user_id,)).fetchone()
            if not student:
                return jsonify([]), 200
            appointments = db.get_appointments_for_student(student["student_id"])
            result = [_format_appointment(a) for a in appointments]
            return jsonify(result), 200
    finally:
        conn.close()


@app.route("/api/appointments", methods=["POST"])
@jwt_required()
def create_appointment():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    if not data:
        return jsonify({"error": "Missing JSON body"}), 400

    conn = db.get_db()
    try:
        student = conn.execute("SELECT student_id FROM student WHERE user_id = ?", (user_id,)).fetchone()
        if not student:
            return jsonify({"error": "Only students can book appointments"}), 403
    finally:
        conn.close()

    provider_id = data.get("providerId")
    service_id = data.get("serviceId")
    slot_id = data.get("slotId")
    scheduled_at = data.get("scheduledAt")

    if not all([provider_id, service_id, slot_id, scheduled_at]):
        return jsonify({"error": "providerId, serviceId, slotId, and scheduledAt are required"}), 400

    appointment = db.create_appointment(
        student_id=student["student_id"],
        provider_id=int(provider_id),
        service_id=int(service_id),
        slot_id=int(slot_id),
        scheduled_at=scheduled_at,
    )

    return jsonify(_format_appointment(appointment)), 201


@app.route("/api/appointments/<int:appointment_id>", methods=["PATCH"])
@jwt_required()
def update_appointment(appointment_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "Missing JSON body"}), 400

    status = data.get("status")
    new_date = data.get("scheduledAt")

    if status:
        db.update_appointment_status(appointment_id, status)
    elif new_date:
        db.reschedule_appointment(appointment_id, new_date)
    else:
        return jsonify({"error": "Provide status or scheduledAt"}), 400

    return jsonify({"success": True}), 200


# ═══════════════════════════════════════════════════════════════════════════════
#  NOTIFICATIONS
# ═══════════════════════════════════════════════════════════════════════════════


@app.route("/api/notifications", methods=["GET"])
@jwt_required()
def get_notifications():
    user_id = int(get_jwt_identity())
    conn = db.get_db()
    try:
        student = conn.execute("SELECT student_id FROM student WHERE user_id = ?", (user_id,)).fetchone()
        if not student:
            return jsonify([]), 200
        notifs = db.get_notifications(student["student_id"])

        # Format for frontend
        result = []
        for n in notifs:
            notif_type = n["type"]
            if notif_type in ("confirmation", "rescheduled"):
                ui_type = "success"
                title = "Appointment Confirmed" if notif_type == "confirmation" else "Appointment Rescheduled"
            elif notif_type == "cancellation":
                ui_type = "error"
                title = "Appointment Cancelled"
            elif notif_type == "reminder":
                ui_type = "info"
                title = "Reminder"
            else:
                ui_type = "info"
                title = notif_type.capitalize()

            # Time ago
            try:
                from datetime import datetime
                sent = datetime.strptime(n["sent_at"], "%Y-%m-%d %H:%M:%S")
                diff = datetime.now() - sent
                if diff.days > 0:
                    time_ago = f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
                elif diff.seconds > 3600:
                    hours = diff.seconds // 3600
                    time_ago = f"{hours} hour{'s' if hours > 1 else ''} ago"
                else:
                    mins = diff.seconds // 60
                    time_ago = f"{mins} minute{'s' if mins > 1 else ''} ago" if mins > 0 else "Just now"
            except Exception:
                time_ago = n["sent_at"]

            result.append({
                "id": str(n["notification_id"]),
                "type": ui_type,
                "title": title,
                "message": n["message"],
                "time": time_ago,
                "unread": not n["is_read"],
            })
        return jsonify(result), 200
    finally:
        conn.close()


@app.route("/api/notifications/<int:notification_id>/read", methods=["PATCH"])
@jwt_required()
def mark_notification_read(notification_id):
    db.mark_notification_read(notification_id)
    return jsonify({"success": True}), 200


# ═══════════════════════════════════════════════════════════════════════════════
#  ADMIN
# ═══════════════════════════════════════════════════════════════════════════════


@app.route("/api/admin/stats", methods=["GET"])
@jwt_required()
def admin_stats():
    user_id = int(get_jwt_identity())
    conn = db.get_db()
    try:
        user = conn.execute("SELECT role FROM user WHERE user_id = ?", (user_id,)).fetchone()
        if not user or user["role"] != "admin":
            return jsonify({"error": "Unauthorized"}), 403
    finally:
        conn.close()

    stats = db.get_admin_stats()
    return jsonify(stats), 200


@app.route("/api/admin/providers/<int:provider_id>/approve", methods=["PATCH"])
@jwt_required()
def approve_provider(provider_id):
    db.approve_provider(provider_id)
    return jsonify({"success": True}), 200


@app.route("/api/admin/providers/<int:provider_id>/reject", methods=["PATCH"])
@jwt_required()
def reject_provider(provider_id):
    db.reject_provider(provider_id)
    return jsonify({"success": True}), 200


# ═══════════════════════════════════════════════════════════════════════════════
#  PROVIDER PORTAL
# ═══════════════════════════════════════════════════════════════════════════════


@app.route("/api/provider/dashboard", methods=["GET"])
@jwt_required()
def provider_dashboard():
    user_id = int(get_jwt_identity())
    conn = db.get_db()
    try:
        provider = conn.execute("SELECT provider_id FROM provider WHERE user_id = ?", (user_id,)).fetchone()
        if not provider:
            return jsonify({"error": "Not a provider"}), 403
    finally:
        conn.close()

    stats = db.get_provider_dashboard_stats(provider["provider_id"])
    return jsonify(stats), 200


# ═══════════════════════════════════════════════════════════════════════════════
#  RUN
# ═══════════════════════════════════════════════════════════════════════════════


if __name__ == "__main__":
    app.run(debug=True, port=5000)
