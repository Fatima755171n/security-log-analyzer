import unittest
from datetime import datetime, timedelta

from src.rules import detect_repeated_failures

BASE = datetime(2026, 3, 2, 9, 0, 0)


def failure(number, seconds, ip="10.0.0.5", user="ali"):
    return {"event_id": "T%d" % number,
            "timestamp": BASE + timedelta(seconds=seconds),
            "username": user, "source_ip": ip,
            "event_type": "login", "status": "failure"}


class TestRepeatedFailures(unittest.TestCase):
    def test_five_failures_in_window_raise_one_alert(self):
        events = [failure(i, i * 60) for i in range(5)]
        alerts = detect_repeated_failures(events)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["entity"], "10.0.0.5")

    def test_four_failures_do_not_alert(self):
        events = [failure(i, i * 60) for i in range(4)]
        self.assertEqual(detect_repeated_failures(events), [])

    def test_failures_spread_beyond_window_do_not_alert(self):
        events = [failure(i, i * 300) for i in range(5)]  # 20 minutes apart
        self.assertEqual(detect_repeated_failures(events), [])

    def test_exactly_ten_minutes_still_counts(self):
        events = [failure(i, i * 150) for i in range(5)]  # first to last = 600 s
        self.assertEqual(len(detect_repeated_failures(events)), 1)

    def test_failures_from_different_ips_are_not_combined(self):
        events = [failure(i, i * 60, ip="10.0.0.%d" % i) for i in range(5)]
        self.assertEqual(detect_repeated_failures(events), [])

    def test_successful_logins_are_ignored(self):
        events = [dict(failure(i, i * 60), status="success") for i in range(5)]
        self.assertEqual(detect_repeated_failures(events), [])

    def test_many_users_gives_high_severity(self):
        events = [failure(i, i * 60, user="user%d" % i) for i in range(5)]
        self.assertEqual(detect_repeated_failures(events)[0]["severity"], "High")

    def test_one_user_gives_medium_severity(self):
        events = [failure(i, i * 60) for i in range(5)]
        self.assertEqual(detect_repeated_failures(events)[0]["severity"], "Medium")

    def test_threshold_is_configurable(self):
        events = [failure(i, i * 60) for i in range(3)]
        self.assertEqual(len(detect_repeated_failures(events, threshold=3)), 1)


if __name__ == "__main__":
    unittest.main()