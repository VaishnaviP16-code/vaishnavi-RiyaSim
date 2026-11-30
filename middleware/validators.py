import re


def check_password_strength(password):
    """Return a list of problems with the password (empty list means OK)."""
    problems = []
    if len(password) < 12:
        problems.append("at least 12 characters")
    if not re.search(r"[A-Z]", password):
        problems.append("an uppercase letter")
    if not re.search(r"[a-z]", password):
        problems.append("a lowercase letter")
    if not re.search(r"[0-9]", password):
        problems.append("a number")
    if not re.search(r"[^A-Za-z0-9]", password):
        problems.append("a symbol")
    return problems


def check_username(username):
    """Return an error message, or None if the username is fine."""
    if not re.fullmatch(r"[A-Za-z0-9_]{3,30}", username):
        return "Username must be 3-30 characters: letters, numbers or underscore only"
    return None


def check_plan_fields(name, price, data_gb, validity_days):
    """Return (error, values). error is None when everything is valid."""
    name = name.strip()
    if not 3 <= len(name) <= 50:
        return "Plan name must be between 3 and 50 characters", None
    try:
        price = float(price)
        data_gb = int(data_gb)
        validity_days = int(validity_days)
    except ValueError:
        return "Price, data and validity must be numbers", None
    if price <= 0 or price > 1000:
        return "Price must be between 0 and 1000", None
    if not 1 <= data_gb <= 1000:
        return "Data must be between 1 and 1000 GB", None
    if not 1 <= validity_days <= 365:
        return "Validity must be between 1 and 365 days", None
    return None, (name, price, data_gb, validity_days)