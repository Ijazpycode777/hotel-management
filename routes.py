from datetime import datetime, date, timedelta
import re
from flask import (
    Blueprint,
    request,
    session,
    redirect,
    url_for,
    jsonify,
    render_template,
)
from sqlalchemy import or_, func
from models import db, User, GuestEntry, AdditionalGuest
from utils.encryption import encrypt_cnic, decrypt_cnic
from utils.validation import (
    validate_cnic,
    validate_name,
    validate_phone,
    validate_guest_counts,
    validate_room_numbers,
    validate_province,
    validate_city,
    validate_address,
    validate_purpose,
)
from utils.pakistan_data import get_provinces, get_cities
from functools import wraps

main_bp = Blueprint("main", __name__)


# ---------- Auth decorator ----------

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("main.login_page"))
        return f(*args, **kwargs)
    return decorated


def api_login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"success": False, "error": "Authentication required."}), 401
        return f(*args, **kwargs)
    return decorated


# ---------- Helpers ----------

def get_current_user():
    return User.query.get(session["user_id"])


def format_cnic_for_display(encrypted_cnic: str) -> str:
    """Decrypt and format CNIC for display (partial mask)."""
    try:
        cnic = decrypt_cnic(encrypted_cnic)
        # Show format: 00000-******-0
        parts = cnic.split("-")
        if len(parts) == 3:
            return f"{parts[0]}-{'*' * 7}-{parts[2]}"
        return "****-****-***"
    except Exception:
        return "****-****-***"


def serialize_entry(entry: GuestEntry) -> dict:
    """Convert a GuestEntry to a JSON-safe dict for API responses."""
    additional = []
    for ag in entry.additional_guests.all():
        additional.append({
            "guest_name": ag.guest_name,
            "cnic_masked": format_cnic_for_display(ag.cnic_encrypted),
        })

    return {
        "id": entry.id,
        "primary_guest_name": entry.primary_guest_name,
        "primary_guest_father_name": entry.primary_guest_father_name,
        "primary_cnic_masked": format_cnic_for_display(entry.primary_cnic_encrypted),
        "address": entry.address,
        "phone": entry.phone or "",
        "country": entry.country,
        "province": entry.province,
        "city": entry.city,
        "male_count": entry.male_count,
        "female_count": entry.female_count,
        "children_count": entry.children_count,
        "total_guests": entry.total_guests,
        "check_in_datetime": entry.check_in_datetime.isoformat() if entry.check_in_datetime else None,
        "check_out_datetime": entry.check_out_datetime.isoformat() if entry.check_out_datetime else None,
        "room_numbers": entry.room_numbers,
        "purpose_of_visit": entry.purpose_of_visit or "",
        "is_verified": entry.is_verified,
        "status": entry.get_status(),
        "additional_guests": additional,
        "created_at": entry.created_at.isoformat() if entry.created_at else None,
    }


# ---------- Page Routes ----------

@main_bp.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("main.login_page"))


@main_bp.route("/login")
def login_page():
    if "user_id" in session:
        return redirect(url_for("main.dashboard"))
    return render_template("login.html")


@main_bp.route("/register")
def register_page():
    if "user_id" in session:
        return redirect(url_for("main.dashboard"))
    return render_template("register.html")


@main_bp.route("/dashboard")
@login_required
def dashboard():
    user = get_current_user()
    return render_template("dashboard.html", user=user)


@main_bp.route("/guest-entry")
@login_required
def guest_entry_page():
    user = get_current_user()
    return render_template("guest_entry.html", user=user)


@main_bp.route("/entries")
@login_required
def entries_page():
    user = get_current_user()
    return render_template("entries_history.html", user=user)


# ---------- API Routes ----------

@main_bp.route("/api/dashboard")
@api_login_required
def dashboard_data():
    user = get_current_user()
    user_id = user.id
    today = datetime.utcnow().date()

    # Today's total entries
    today_count = (
        GuestEntry.query
        .filter(
            GuestEntry.user_id == user_id,
            func.date(GuestEntry.check_in_datetime) == today,
        )
        .count()
    )

    # Currently checked in (no check-out)
    checked_in_count = (
        GuestEntry.query
        .filter(
            GuestEntry.user_id == user_id,
            GuestEntry.check_out_datetime.is_(None),
        )
        .count()
    )

    # Today's arrivals
    today_entries = (
        GuestEntry.query
        .filter(
            GuestEntry.user_id == user_id,
            func.date(GuestEntry.check_in_datetime) == today,
        )
        .order_by(GuestEntry.check_in_datetime.desc())
        .limit(10)
        .all()
    )

    # Occupied rooms today
    occupied_rooms = set()
    for entry in today_entries:
        for room in entry.room_numbers.split(","):
            room_clean = room.strip()
            if room_clean:
                occupied_rooms.add(room_clean)

    # All checked-in entries (across all dates) for room status
    all_checked_in = (
        GuestEntry.query
        .filter(
            GuestEntry.user_id == user_id,
            GuestEntry.check_out_datetime.is_(None),
        )
        .order_by(GuestEntry.check_in_datetime.desc())
        .all()
    )

    all_occupied_rooms = set()
    for entry in all_checked_in:
        for room in entry.room_numbers.split(","):
            room_clean = room.strip()
            if room_clean:
                all_occupied_rooms.add(room_clean)

    return jsonify({
        "hotel_name": user.hotel_name,
        "today_date": today.isoformat(),
        "today_entries_count": today_count,
        "checked_in_count": checked_in_count,
        "occupied_rooms_count": len(all_occupied_rooms),
        "total_guests_today": sum(e.total_guests for e in today_entries),
        "today_entries": [serialize_entry(e) for e in today_entries],
        "recent_checked_in": [serialize_entry(e) for e in all_checked_in[:10]],
    })


@main_bp.route("/api/provinces")
@api_login_required
def provinces():
    return jsonify({"provinces": get_provinces()})


@main_bp.route("/api/cities/<province>")
@api_login_required
def cities(province):
    cities_list = get_cities(province)
    if not cities_list:
        return jsonify({"error": "Invalid province."}), 400
    return jsonify({"cities": cities_list})


@main_bp.route("/api/guest-entry", methods=["POST"])
@api_login_required
def create_guest_entry():
    user = get_current_user()
    data = request.get_json(silent=True) or {}

    # --- Extract and validate primary CNIC ---
    primary_cnic = (data.get("primary_cnic") or "").strip()
    valid, msg = validate_cnic(primary_cnic)
    if not valid:
        return jsonify({"success": False, "error": msg}), 400

    # --- Validate names ---
    guest_name = (data.get("guest_name") or "").strip()
    valid, msg = validate_name(guest_name, "Guest name")
    if not valid:
        return jsonify({"success": False, "error": msg}), 400

    father_name = (data.get("father_name") or "").strip()
    valid, msg = validate_name(father_name, "Father name")
    if not valid:
        return jsonify({"success": False, "error": msg}), 400

    # --- Validate additional guests ---
    additional_guests_data = data.get("additional_guests") or []
    for idx, ag in enumerate(additional_guests_data):
        ag_name = (ag.get("guest_name") or "").strip()
        valid, msg = validate_name(ag_name, f"Additional guest {idx + 1} name")
        if not valid:
            return jsonify({"success": False, "error": msg}), 400
        ag_cnic = (ag.get("cnic") or "").strip()
        valid, msg = validate_cnic(ag_cnic)
        if not valid:
            return jsonify({"success": False, "error": f"Additional guest {idx + 1}: {msg}"}), 400

    # --- Address ---
    address = (data.get("address") or "").strip()
    valid, msg = validate_address(address)
    if not valid:
        return jsonify({"success": False, "error": msg}), 400

    # --- Guest counts ---
    try:
        male = int(data.get("male_count", 1))
        female = int(data.get("female_count", 0))
        children = int(data.get("children_count", 0))
    except (ValueError, TypeError):
        return jsonify({"success": False, "error": "Guest counts must be valid numbers."}), 400

    valid, msg = validate_guest_counts(male, female, children)
    if not valid:
        return jsonify({"success": False, "error": msg}), 400

    # --- Phone (optional) ---
    phone = (data.get("phone") or "").strip()
    valid, msg = validate_phone(phone)
    if not valid:
        return jsonify({"success": False, "error": msg}), 400

    # --- Province ---
    province = (data.get("province") or "").strip()
    valid, msg = validate_province(province)
    if not valid:
        return jsonify({"success": False, "error": msg}), 400

    # --- City ---
    city = (data.get("city") or "").strip()
    valid, msg = validate_city(province, city)
    if not valid:
        return jsonify({"success": False, "error": msg}), 400

    # --- Room numbers ---
    room_numbers = (data.get("room_numbers") or "").strip()
    valid, msg = validate_room_numbers(room_numbers)
    if not valid:
        return jsonify({"success": False, "error": msg}), 400

    # --- Purpose (optional) ---
    purpose = (data.get("purpose_of_visit") or "").strip()
    valid, msg = validate_purpose(purpose)
    if not valid:
        return jsonify({"success": False, "error": msg}), 400

    # --- Verified ---
    is_verified = data.get("is_verified", False)
    if isinstance(is_verified, str):
        is_verified = is_verified.lower() in ("true", "1", "yes")
    else:
        is_verified = bool(is_verified)

    # --- Create entry ---
    entry = GuestEntry(
        user_id=user.id,
        primary_guest_name=guest_name,
        primary_guest_father_name=father_name,
        primary_cnic_encrypted=encrypt_cnic(primary_cnic),
        address=address,
        phone=phone if phone else None,
        country="Pakistan",
        province=province,
        city=city,
        male_count=male,
        female_count=female,
        children_count=children,
        total_guests=male + female + children,
        check_in_datetime=datetime.utcnow(),
        room_numbers=room_numbers,
        purpose_of_visit=purpose if purpose else None,
        is_verified=is_verified,
    )

    db.session.add(entry)
    db.session.flush()  # Get entry.id

    # --- Create additional guests ---
    for ag_data in additional_guests_data:
        ag = AdditionalGuest(
            entry_id=entry.id,
            guest_name=(ag_data.get("guest_name") or "").strip(),
            cnic_encrypted=encrypt_cnic((ag_data.get("cnic") or "").strip()),
        )
        db.session.add(ag)

    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return (
            jsonify({"success": False, "error": "Failed to save entry. Please try again."}),
            500,
        )

    return jsonify({
        "success": True,
        "message": "Guest entry recorded successfully.",
        "entry_id": entry.id,
    })


@main_bp.route("/api/entries", methods=["GET"])
@api_login_required
def get_entries():
    user = get_current_user()

    # Pagination
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 15, type=int)
    if per_page < 1 or per_page > 100:
        per_page = 15
    if page < 1:
        page = 1

    # Date filter
    date_filter = request.args.get("date", "").strip()
    search = request.args.get("search", "").strip()
    status_filter = request.args.get("status", "").strip()

    query = GuestEntry.query.filter(GuestEntry.user_id == user.id)

    if date_filter:
        try:
            filter_date = date.fromisoformat(date_filter)
            query = query.filter(func.date(GuestEntry.check_in_datetime) == filter_date)
        except ValueError:
            pass

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                GuestEntry.primary_guest_name.ilike(search_term),
                GuestEntry.room_numbers.ilike(search_term),
                GuestEntry.city.ilike(search_term),
                GuestEntry.province.ilike(search_term),
            )
        )

    if status_filter == "checked-in":
        query = query.filter(GuestEntry.check_out_datetime.is_(None))
    elif status_filter == "checked-out":
        query = query.filter(GuestEntry.check_out_datetime.isnot(None))

    total = query.count()
    entries = (
        query.order_by(GuestEntry.check_in_datetime.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return jsonify({
        "entries": [serialize_entry(e) for e in entries],
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page if total > 0 else 1,
    })


@main_bp.route("/api/entries/<int:entry_id>", methods=["GET"])
@api_login_required
def get_entry(entry_id):
    user = get_current_user()
    entry = GuestEntry.query.filter_by(id=entry_id, user_id=user.id).first()
    if not entry:
        return jsonify({"success": False, "error": "Entry not found."}), 404
    return jsonify({"success": True, "entry": serialize_entry(entry)})


@main_bp.route("/api/entries/<int:entry_id>/checkout", methods=["PATCH"])
@api_login_required
def checkout_entry(entry_id):
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    checkout_str = (data.get("check_out_datetime") or "").strip()

    if not checkout_str:
        return jsonify({"success": False, "error": "Check-out date/time is required."}), 400

    try:
        checkout_dt = datetime.fromisoformat(checkout_str)
    except ValueError:
        return jsonify({"success": False, "error": "Invalid date/time format."}), 400

    entry = GuestEntry.query.filter_by(id=entry_id, user_id=user.id).first()
    if not entry:
        return jsonify({"success": False, "error": "Entry not found."}), 404

    if entry.check_out_datetime:
        return jsonify({"success": False, "error": "Guest has already checked out."}), 400

    if checkout_dt <= entry.check_in_datetime:
        return jsonify({"success": False, "error": "Check-out time must be after check-in time."}), 400

    entry.check_out_datetime = checkout_dt

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"success": False, "error": "Failed to update. Please try again."}), 500

    return jsonify({"success": True, "message": "Check-out recorded successfully."})


@main_bp.route("/api/entries/<int:entry_id>", methods=["DELETE"])
@api_login_required
def delete_entry(entry_id):
    user = get_current_user()
    entry = GuestEntry.query.filter_by(id=entry_id, user_id=user.id).first()
    if not entry:
        return jsonify({"success": False, "error": "Entry not found."}), 404

    try:
        db.session.delete(entry)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"success": False, "error": "Failed to delete entry."}), 500

    return jsonify({"success": True, "message": "Entry deleted successfully."})
