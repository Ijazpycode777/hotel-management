from datetime import datetime, date
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)
    hotel_name = db.Column(db.String(150), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    guest_entries = db.relationship(
        "GuestEntry", backref="user", lazy="dynamic", cascade="all, delete-orphan"
    )


class GuestEntry(db.Model):
    __tablename__ = "guest_entries"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)

    # Primary guest info
    primary_guest_name = db.Column(db.String(100), nullable=False)
    primary_guest_father_name = db.Column(db.String(100), nullable=False)
    primary_cnic_encrypted = db.Column(db.Text, nullable=False)

    # Contact & location
    address = db.Column(db.String(300), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    country = db.Column(db.String(50), nullable=False, default="Pakistan")
    province = db.Column(db.String(50), nullable=False)
    city = db.Column(db.String(50), nullable=False)

    # Guest counts
    male_count = db.Column(db.Integer, nullable=False, default=1)
    female_count = db.Column(db.Integer, nullable=False, default=0)
    children_count = db.Column(db.Integer, nullable=False, default=0)
    total_guests = db.Column(db.Integer, nullable=False, default=1)

    # Dates
    check_in_datetime = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    check_out_datetime = db.Column(db.DateTime, nullable=True)

    # Room & purpose
    room_numbers = db.Column(db.String(200), nullable=False)
    purpose_of_visit = db.Column(db.String(200), nullable=True)
    is_verified = db.Column(db.Boolean, nullable=False, default=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Additional guests (accompanying persons)
    additional_guests = db.relationship(
        "AdditionalGuest",
        backref="entry",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )

    def get_check_in_date(self) -> date:
        return self.check_in_datetime.date() if self.check_in_datetime else None

    def get_status(self) -> str:
        if self.check_out_datetime:
            return "checked-out"
        return "checked-in"


class AdditionalGuest(db.Model):
    __tablename__ = "additional_guests"

    id = db.Column(db.Integer, primary_key=True)
    entry_id = db.Column(
        db.Integer, db.ForeignKey("guest_entries.id"), nullable=False, index=True
    )
    guest_name = db.Column(db.String(100), nullable=False)
    cnic_encrypted = db.Column(db.Text, nullable=False)
