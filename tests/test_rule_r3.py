import unittest
from datetime import datetime, timedelta

from src.rules import detect_privileged_role_change

BASE = datetime(2026, 3, 2, 9, 0, 0)


def role_event(number, status="admin_granted", user="intern01",
               event_type="role_change"):
    return {"event_id": "T%d" % number,
            "timestamp": BASE + timedelta(seconds=number),
            "username": user, "source_ip": "10.0.0.7",
            "event_type": event_type, "status": status}


class TestPrivilegedRoleChange(unittest.TestCase):
    def test_admin_grant_raises_a_high_alert(self):
        alerts = detect_privileged_role_change([role_event(1)])
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["severity"], "High")
        self.assertEqual(alerts[0]["entity"], "intern01")

    def test_standard_grant_does_not_alert(self):
        events = [role_event(1, status="standard_granted")]
        self.assertEqual(detect_privileged_role_change(events), [])

    def test_only_role_change_events_count(self):
        events = [role_event(1, event_type="login")]
        self.assertEqual(detect_privileged_role_change(events), [])

    def test_two_admin_grants_raise_two_alerts(self):
        events = [role_event(1), role_event(2, user="clerk02")]
        self.assertEqual(len(detect_privileged_role_change(events)), 2)

    def test_alert_names_the_user_and_the_event(self):
        alert = detect_privileged_role_change([role_event(1)])[0]
        self.assertIn("intern01", alert["evidence"])
        self.assertEqual(alert["event_ids"], ["T1"])


if __name__ == "__main__":
    unittest.main()