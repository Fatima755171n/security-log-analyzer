import csv

ALERT_COLUMNS = ["alert_id", "timestamp", "rule_name",
                 "severity", "entity", "evidence"]


def build_alerts(raw_alerts):
    """Sort alerts by time and give each one an ID (A0001, A0002, ...)."""
    ordered = sorted(raw_alerts,
                     key=lambda a: (a["timestamp"], a["rule_name"]))
    result = []
    for number, alert in enumerate(ordered, start=1):
        row = dict(alert)
        row["alert_id"] = "A%04d" % number
        row["timestamp"] = alert["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
        result.append(row)
    return result


def write_alerts(path, alerts):
    """Save alerts to a CSV file with a header row."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=ALERT_COLUMNS,
                                extrasaction="ignore")
        writer.writeheader()
        writer.writerows(alerts)