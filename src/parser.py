import csv

from src.validator import REQUIRED_COLUMNS, validate_row


def load_events(path):
    """Return (events, errors).

    events: list of valid event dicts, sorted by timestamp.
    errors: list of {"line": int, "reason": str} for rejected rows.
    """
    events, errors, seen_ids = [], [], set()

    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        missing_cols = [c for c in REQUIRED_COLUMNS
                        if c not in (reader.fieldnames or [])]
        if missing_cols:
            raise ValueError("CSV is missing column(s): " + ", ".join(missing_cols))

        for row in reader:
            event, reason = validate_row(row)
            if event is None:
                errors.append({"line": reader.line_num, "reason": reason})
                continue
            if event["event_id"] in seen_ids:
                errors.append({"line": reader.line_num,
                               "reason": "duplicate event_id: " + event["event_id"]})
                continue
            seen_ids.add(event["event_id"])
            events.append(event)

    events.sort(key=lambda e: e["timestamp"])
    return events, errors


if __name__ == "__main__":
    events, errors = load_events("data/synthetic_logs.csv")
    print(len(events), "valid events")
    print(len(errors), "rejected rows")
    for e in errors:
        print("  line", e["line"], "-", e["reason"])