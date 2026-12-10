import ipaddress
from datetime import datetime

REQUIRED_COLUMNS = ["event_id", "timestamp", "username",
                    "source_ip", "event_type", "status"]
TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"
VALID_EVENT_TYPES = {"login", "logout", "role_change"}
VALID_STATUSES = {"success", "failure", "admin_granted", "standard_granted"}


def check_missing(row):
    """Return an error message if any field is empty, else None."""
    missing = [c for c in REQUIRED_COLUMNS if not (row.get(c) or "").strip()]
    if missing:
        return "missing value(s): " + ", ".join(missing)
    return None


def check_ip(row):
    """Return an error message if source_ip is not a valid IP, else None."""
    value = (row.get("source_ip") or "").strip()
    try:
        ipaddress.ip_address(value)
    except ValueError:
        return "invalid IP address: " + value
    return None


def check_timestamp(row):
    """Return an error message if timestamp is not YYYY-MM-DD HH:MM:SS, else None."""
    value = (row.get("timestamp") or "").strip()
    try:
        datetime.strptime(value, TIMESTAMP_FORMAT)
    except ValueError:
        return "invalid timestamp: " + value
    return None


def check_event_type(row):
    """Return an error message if event_type is not an allowed value, else None."""
    value = (row.get("event_type") or "").strip()
    if value not in VALID_EVENT_TYPES:
        return "invalid event_type: " + value
    return None


def check_status(row):
    """Return an error message if status is not an allowed value, else None."""
    value = (row.get("status") or "").strip()
    if value not in VALID_STATUSES:
        return "invalid status: " + value
    return None


if __name__ == "__main__":
    good = {"event_id": "E1", "timestamp": "2026-03-02 08:00:00",
            "username": "ali", "source_ip": "10.0.0.1",
            "event_type": "login", "status": "success"}

    print(check_missing(good))
    print(check_missing(dict(good, username="")))
    print(check_ip(good))
    print(check_ip(dict(good, source_ip="999.1.1.1")))
    print(check_ip(dict(good, source_ip="abc")))
    print(check_timestamp(good))
    print(check_timestamp(dict(good, timestamp="not-a-date")))
    print(check_timestamp(dict(good, timestamp="2026-13-45 08:00:00")))
    print(check_timestamp(dict(good, timestamp="2026-03-02")))
    print(check_event_type(good))
    print(check_event_type(dict(good, event_type="hack")))
    print(check_status(good))
    print(check_status(dict(good, status="maybe")))