import csv
from datetime import datetime, timedelta

LOGS = "data/synthetic_logs.csv"
LABELS = "data/expected_labels.csv"
FORMAT = "%Y-%m-%d %H:%M:%S"


def burst(first_number, start, ip, user, count, gap_seconds, label):
    """`count` successful logins from one IP, `gap_seconds` apart."""
    rows = []
    moment = start
    for i in range(count):
        rows.append(("E%d" % (first_number + i), moment.strftime(FORMAT),
                     user, ip, "login", "success", label))
        moment += timedelta(seconds=gap_seconds)
    return rows


def all_rows():
    """Rows for R3 (E201 to E204) and R4 (E301 to E359)."""
    rows = [
        ("E201", "2026-03-04 09:00:00", "intern01", "10.0.2.10",
         "role_change", "admin_granted", "suspicious"),
        ("E202", "2026-03-04 09:30:00", "clerk02", "10.0.2.11",
         "role_change", "admin_granted", "suspicious"),
        ("E203", "2026-03-04 10:00:00", "intern03", "10.0.2.12",
         "role_change", "standard_granted", "boundary"),
        ("E204", "2026-03-04 10:30:00", "hina", "10.0.2.13",
         "login", "success", "normal"),
    ]
    # 20 events in 57 seconds: should alert
    rows += burst(301, datetime(2026, 3, 4, 11, 0, 0), "10.0.3.10", "bot01",
                  20, 3, "suspicious")
    # 19 events in 54 seconds: one below the threshold
    rows += burst(321, datetime(2026, 3, 4, 12, 0, 0), "10.0.3.11", "bot02",
                  19, 3, "boundary")
    # 20 events over 76 seconds: never 20 inside one minute
    rows += burst(340, datetime(2026, 3, 4, 13, 0, 0), "10.0.3.12", "bot03",
                  20, 4, "boundary")
    return rows


def append_lines(path, rows):
    """Append rows to a CSV file, starting a new line first if needed."""
    with open(path, "rb") as f:
        data = f.read()
    needs_break = bool(data) and not data.endswith(b"\n")
    with open(path, "a", newline="", encoding="utf-8") as f:
        if needs_break:
            f.write("\r\n")
        csv.writer(f).writerows(rows)


def main():
    with open(LABELS, newline="", encoding="utf-8") as f:
        done = {row[0] for row in csv.reader(f) if row}
    if "E201" in done:
        print("The R3 and R4 rows are already in the dataset.")
        return 0
    rows = all_rows()
    append_lines(LOGS, [r[:6] for r in rows])
    append_lines(LABELS, [(r[0], r[6]) for r in rows])
    print("Added", len(rows), "rows to the dataset and the labels.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())