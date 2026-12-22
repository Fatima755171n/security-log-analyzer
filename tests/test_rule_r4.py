import unittest
from datetime import datetime, timedelta

from src.rules import detect_event_volume

BASE = datetime(2026, 3, 2, 9, 0, 0)


def ev(number, seconds, ip="10.0.0.9"):
    return {"event_id": "T%d" % number,
            "timestamp": BASE + timedelta(seconds=seconds),
            "username": "bot", "source_ip": ip,
            "event_type": "login", "status": "success"}


class TestEventVolume(unittest.TestCase):
    def test_twenty_events_in_a_minute_raise_one_alert(self):
        events = [ev(i, i * 3) for i in range(20)]  # last event at 57 s
        alerts = detect_event_volume(events)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["severity"], "Medium")
        self.assertEqual(alerts[0]["entity"], "10.0.0.9")

    def test_nineteen_events_do_not_alert(self):
        events = [ev(i, i * 3) for i in range(19)]
        self.assertEqual(detect_event_volume(events), [])

    def test_twenty_events_spread_over_76_seconds_do_not_alert(self):
        events = [ev(i, i * 4) for i in range(20)]  # at most 16 in any minute
        self.assertEqual(detect_event_volume(events), [])

    def test_exactly_sixty_seconds_still_counts(self):
        seconds = [0] + list(range(1, 19)) + [60]  # 20 events, first to last = 60 s
        events = [ev(n, s) for n, s in enumerate(seconds)]
        self.assertEqual(len(detect_event_volume(events)), 1)

    def test_events_from_different_ips_are_not_combined(self):
        events = [ev(i, i, ip="10.0.0.%d" % i) for i in range(20)]
        self.assertEqual(detect_event_volume(events), [])

    def test_threshold_is_configurable(self):
        events = [ev(i, i) for i in range(5)]
        self.assertEqual(len(detect_event_volume(events, threshold=5)), 1)

    def test_one_alert_per_burst(self):
        events = [ev(i, i) for i in range(30)]
        alerts = detect_event_volume(events)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(len(alerts[0]["event_ids"]), 20)


if __name__ == "__main__":
    unittest.main()