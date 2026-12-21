from datetime import timedelta


def detect_repeated_failures(events, threshold=5, window_minutes=10):
    """R1: `threshold` or more failed logins from one IP inside the window.

    Returns a list of alert dictionaries (the alert ID is added later).
    Severity is High if the failures target 3 or more different users,
    otherwise Medium.
    """
    window = timedelta(minutes=window_minutes)

    failures = {}
    for e in events:
        if e["event_type"] == "login" and e["status"] == "failure":
            failures.setdefault(e["source_ip"], []).append(e)

    alerts = []
    for ip, items in failures.items():
        start = 0
        for end in range(len(items)):
            while items[end]["timestamp"] - items[start]["timestamp"] > window:
                start += 1
            if end - start + 1 >= threshold:
                group = items[start:end + 1]
                users = sorted({e["username"] for e in group})
                first = group[0]["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
                last = group[-1]["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
                alerts.append({
                    "timestamp": group[-1]["timestamp"],
                    "rule_name": "R1 Repeated failed logins",
                    "severity": "High" if len(users) >= 3 else "Medium",
                    "entity": ip,
                    "evidence": "%d failed logins from %s between %s and %s; users: %s"
                                % (len(group), ip, first, last, ", ".join(users)),
                })
                start = end + 1  # one alert per burst
    return alerts