import re


def validate_cnic(cnic: str) -> tuple[bool, str]:
    """Validate CNIC format: 00000-0000000-0"""
    if not cnic or not cnic.strip():
        return False, "CNIC is required."
    pattern = r"^\d{5}-\d{7}-\d{1}$"
    if not re.match(pattern, cnic.strip()):
        return False, "CNIC must be in format: 00000-0000000-0"
    return True, ""


def validate_name(name: str, field: str = "Name") -> tuple[bool, str]:
    """Validate a name field."""
    if not name or not name.strip():
        return False, f"{field} is required."
    name = name.strip()
    if len(name) < 2:
        return False, f"{field} must be at least 2 characters."
    if len(name) > 100:
        return False, f"{field} must not exceed 100 characters."
    if not re.match(r"^[a-zA-Z\s.'-]+$", name):
        return False, f"{field} contains invalid characters."
    return True, ""


def validate_phone(phone: str) -> tuple[bool, str]:
    """Validate optional phone number (Pakistani format)."""
    if not phone or not phone.strip():
        return True, ""  # Optional field
    phone = phone.strip()
    pattern = r"^\+?92\d{9,10}$|^0\d{10}$|^\d{11}$"
    if not re.match(pattern, phone):
        return False, "Phone number must be a valid Pakistani number."
    return True, ""


def validate_guest_counts(male: int, female: int, children: int) -> tuple[bool, str]:
    """Validate guest count fields."""
    total = male + female + children
    if total < 1:
        return False, "At least 1 guest must be specified."
    if total > 50:
        return False, "Total guests cannot exceed 50."
    if male < 0 or female < 0 or children < 0:
        return False, "Guest counts cannot be negative."
    return True, ""


def validate_room_numbers(rooms: str) -> tuple[bool, str]:
    """Validate room numbers - can contain integers, letters, symbols, comma-separated."""
    if not rooms or not rooms.strip():
        return False, "Room number is required."
    rooms = rooms.strip()
    if len(rooms) > 200:
        return False, "Room numbers field is too long."
    # Allow alphanumeric, hyphens, slashes, commas, spaces
    if not re.match(r"^[a-zA-Z0-9\-/,\s]+$", rooms):
        return False, "Room numbers contain invalid characters."
    return True, ""


def validate_province(province: str) -> tuple[bool, str]:
    """Validate province selection."""
    if not province or not province.strip():
        return False, "Province is required."
    from utils.pakistan_data import PAKISTAN_PROVINCES
    if province not in PAKISTAN_PROVINCES:
        return False, "Invalid province selected."
    return True, ""


def validate_city(province: str, city: str) -> tuple[bool, str]:
    """Validate city against province."""
    if not city or not city.strip():
        return False, "City is required."
    from utils.pakistan_data import get_cities
    cities = get_cities(province)
    if city not in cities:
        return False, "Invalid city for the selected province."
    return True, ""


def validate_address(address: str) -> tuple[bool, str]:
    """Validate address field."""
    if not address or not address.strip():
        return False, "Address is required."
    if len(address.strip()) < 5:
        return False, "Address must be at least 5 characters."
    if len(address.strip()) > 300:
        return False, "Address must not exceed 300 characters."
    return True, ""


def validate_purpose(purpose: str) -> tuple[bool, str]:
    """Validate optional purpose of visit."""
    if purpose and len(purpose.strip()) > 200:
        return False, "Purpose of visit must not exceed 200 characters."
    return True, ""


def validate_username(username: str) -> tuple[bool, str]:
    """Validate username."""
    if not username or not username.strip():
        return False, "Username is required."
    username = username.strip()
    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if len(username) > 50:
        return False, "Username must not exceed 50 characters."
    if not re.match(r"^[a-zA-Z0-9_]+$", username):
        return False, "Username can only contain letters, numbers, and underscores."
    return True, ""


def validate_password(password: str) -> tuple[bool, str]:
    """Validate password."""
    if not password:
        return False, "Password is required."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    if len(password) > 128:
        return False, "Password must not exceed 128 characters."
    return True, ""


def validate_hotel_name(hotel_name: str) -> tuple[bool, str]:
    """Validate hotel name."""
    if not hotel_name or not hotel_name.strip():
        return False, "Hotel name is required."
    if len(hotel_name.strip()) < 2:
        return False, "Hotel name must be at least 2 characters."
    if len(hotel_name.strip()) > 150:
        return False, "Hotel name must not exceed 150 characters."
    return True, ""
