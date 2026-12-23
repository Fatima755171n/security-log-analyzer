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
                    "event_ids": [e["event_id"] for e in group],
                })
                start = end + 1  # one alert per burst
    return alerts


def detect_success_after_failures(events, threshold=3, window_minutes=30):
    """R2: a successful login after `threshold` or more failures
    for the same user and IP inside the window before the success.

    `events` must be sorted by time (the parser does this).
    Returns a list of alert dictionaries (the alert ID is added later).
    """
    window = timedelta(minutes=window_minutes)
    recent = {}  # (user, ip) -> failed events since the last success
    alerts = []
    for e in events:
        if e["event_type"] != "login":
            continue
        key = (e["username"], e["source_ip"])
        if e["status"] == "failure":
            recent.setdefault(key, []).append(e)
        elif e["status"] == "success":
            failures = [f for f in recent.pop(key, [])
                        if e["timestamp"] - f["timestamp"] <= window]
            if len(failures) >= threshold:
                when = e["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
                alerts.append({
                    "timestamp": e["timestamp"],
                    "rule_name": "R2 Success after failures",
                    "severity": "High",
                    "entity": "%s (%s)" % (e["username"], e["source_ip"]),
                    "evidence": "%d failed logins for %s from %s within %d minutes "
                                "before a successful login at %s"
                                % (len(failures), e["username"],
                                   e["source_ip"], window_minutes, when),
                    "event_ids": [f["event_id"] for f in failures] + [e["event_id"]],
                })
    return alerts


def detect_privileged_role_change(events):
    """R3: a role-change event that grants administrator rights."""
    alerts = []
    for e in events:
        if e["event_type"] == "role_change" and e["status"] == "admin_granted":
            when = e["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
            alerts.append({
                "timestamp": e["timestamp"],
                "rule_name": "R3 Privileged role change",
                "severity": "High",
                "entity": e["username"],
                "evidence": "administrator rights granted to %s (event from %s) at %s"
                            % (e["username"], e["source_ip"], when),
                "event_ids": [e["event_id"]],
            })
    return alerts


def detect_event_volume(events, threshold=20, window_seconds=60):
    """R4: `threshold` or more events (of any type) from one IP inside the window.

    One alert is raised per burst.
    """
    window = timedelta(seconds=window_seconds)

    by_ip = {}
    for e in events:
        by_ip.setdefault(e["source_ip"], []).append(e)

    alerts = []
    for ip, items in by_ip.items():
        start = 0
        for end in range(len(items)):
            while items[end]["timestamp"] - items[start]["timestamp"] > window:
                start += 1
            if end - start + 1 >= threshold:
                group = items[start:end + 1]
                first = group[0]["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
                last = group[-1]["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
                alerts.append({
                    "timestamp": group[-1]["timestamp"],
                    "rule_name": "R4 Unusual event volume",
                    "severity": "Medium",
                    "entity": ip,
                    "evidence": "%d events from %s between %s and %s"
                                % (len(group), ip, first, last),
                    "event_ids": [e["event_id"] for e in group],
                })
                start = end + 1  # one alert per burst
    return alerts
    