import unittest
from datetime import datetime, timedelta

from src.rules import detect_success_after_failures

BASE = datetime(2026, 3, 2, 9, 0, 0)


def login(number, seconds, status, ip="10.0.0.5", user="ali"):
    return {"event_id": "T%d" % number,
            "timestamp": BASE + timedelta(seconds=seconds),
            "username": user, "source_ip": ip,
            "event_type": "login", "status": status}


class TestSuccessAfterFailures(unittest.TestCase):
    def test_three_failures_then_success_alerts(self):
        events = [login(1, 0, "failure"), login(2, 30, "failure"),
                  login(3, 60, "failure"), login(4, 90, "success")]
        alerts = detect_success_after_failures(events)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["severity"], "High")

    def test_two_failures_then_success_do_not_alert(self):
        events = [login(1, 0, "failure"), login(2, 30, "failure"),
                  login(3, 60, "success")]
        self.assertEqual(detect_success_after_failures(events), [])

    def test_failures_of_another_user_do_not_count(self):
        events = [login(i, i * 30, "failure", user="sara") for i in range(3)]
        events.append(login(9, 200, "success", user="ali"))
        self.assertEqual(detect_success_after_failures(events), [])

    def test_failures_from_another_ip_do_not_count(self):
        events = [login(i, i * 30, "failure", ip="10.0.0.9") for i in range(3)]
        events.append(login(9, 200, "success", ip="10.0.0.5"))
        self.assertEqual(detect_success_after_failures(events), [])

    def test_old_failures_outside_window_do_not_count(self):
        events = [login(i, i * 30, "failure") for i in range(3)]
        events.append(login(9, 4000, "success"))  # more than 30 minutes later
        self.assertEqual(detect_success_after_failures(events), [])

    def test_alert_fires_once_per_success(self):
        events = [login(i, i * 30, "failure") for i in range(3)]
        events += [login(8, 100, "success"), login(9, 130, "success")]
        self.assertEqual(len(detect_success_after_failures(events)), 1)

    def test_failures_without_success_do_not_alert(self):
        events = [login(i, i * 30, "failure") for i in range(4)]
        self.assertEqual(detect_success_after_failures(events), [])

    def test_threshold_is_configurable(self):
        events = [login(1, 0, "failure"), login(2, 30, "failure"),
                  login(3, 60, "success")]
        self.assertEqual(
            len(detect_success_after_failures(events, threshold=2)), 1)


if __name__ == "__main__":
    unittest.main()