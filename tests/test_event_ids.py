import unittest
from datetime import datetime, timedelta

from src.rules import detect_repeated_failures, detect_success_after_failures

BASE = datetime(2026, 3, 2, 9, 0, 0)


def event(number, seconds, status):
    return {"event_id": "T%d" % number,
            "timestamp": BASE + timedelta(seconds=seconds),
            "username": "ali", "source_ip": "10.0.0.5",
            "event_type": "login", "status": status}


class TestEventIds(unittest.TestCase):
    def test_r1_alert_lists_the_failed_events(self):
        events = [event(i, i * 60, "failure") for i in range(5)]
        alert = detect_repeated_failures(events)[0]
        self.assertEqual(alert["event_ids"], ["T0", "T1", "T2", "T3", "T4"])

    def test_r2_alert_lists_failures_and_the_success(self):
        events = [event(i, i * 30, "failure") for i in range(3)]
        events.append(event(9, 100, "success"))
        alert = detect_success_after_failures(events)[0]
        self.assertEqual(alert["event_ids"], ["T0", "T1", "T2", "T9"])


if __name__ == "__main__":
    unittest.main()