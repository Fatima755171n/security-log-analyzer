import csv
import os
import tempfile
import unittest
from datetime import datetime

from src.alerts import ALERT_COLUMNS, build_alerts, write_alerts


def raw(timestamp, rule="R1 Repeated failed logins"):
    return {"timestamp": timestamp, "rule_name": rule, "severity": "Medium",
            "entity": "10.0.0.5", "evidence": "example"}


class TestAlerts(unittest.TestCase):
    def test_alert_ids_are_numbered_in_time_order(self):
        later = raw(datetime(2026, 3, 2, 10, 0, 0))
        earlier = raw(datetime(2026, 3, 2, 9, 0, 0))
        alerts = build_alerts([later, earlier])
        self.assertEqual([a["alert_id"] for a in alerts], ["A0001", "A0002"])
        self.assertEqual(alerts[0]["timestamp"], "2026-03-02 09:00:00")

    def test_no_alerts_gives_empty_list(self):
        self.assertEqual(build_alerts([]), [])

    def test_alert_has_all_required_fields(self):
        alert = build_alerts([raw(datetime(2026, 3, 2, 9, 0, 0))])[0]
        self.assertEqual(sorted(alert), sorted(ALERT_COLUMNS))

    def test_write_alerts_creates_csv_with_header_and_rows(self):
        alerts = build_alerts([raw(datetime(2026, 3, 2, 9, 0, 0))])
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "alerts.csv")
            write_alerts(path, alerts)
            with open(path, newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["alert_id"], "A0001")
        self.assertEqual(rows[0]["rule_name"], "R1 Repeated failed logins")


if __name__ == "__main__":
    unittest.main()