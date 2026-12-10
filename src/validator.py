REQUIRED_COLUMNS = ["event_id", "timestamp", "username",
                    "source_ip", "event_type", "status"]


def check_missing(row):
    """Return an error message if any field is empty, else None."""
    missing = [c for c in REQUIRED_COLUMNS if not (row.get(c) or "").strip()]
    if missing:
        return "missing value(s): " + ", ".join(missing)
    return None


if __name__ == "__main__":
    good = {"event_id": "E1", "timestamp": "2026-03-02 08:00:00",
            "username": "ali", "source_ip": "10.0.0.1",
            "event_type": "login", "status": "success"}
    bad = dict(good, username="")

    print(check_missing(good))
    print(check_missing(bad))