import contextlib
import csv
import io
import os
import tempfile
import unittest

from src.main import main

HEADER = "event_id,timestamp,username,source_ip,event_type,status\n"
SUSPICIOUS_ROWS = (
    "E1,2026-03-02 09:00:00,ali,10.0.0.5,login,failure\n"
    "E2,2026-03-02 09:01:00,ali,10.0.0.5,login,failure\n"
    "E3,2026-03-02 09:02:00,ali,10.0.0.5,login,failure\n"
    "E4,2026-03-02 09:03:00,ali,10.0.0.5,login,failure\n"
    "E5,2026-03-02 09:04:00,ali,10.0.0.5,login,failure\n"
    "E6,2026-03-02 09:05:00,ali,10.0.0.5,login,success\n"
    "E7,not-a-date,sara,10.0.0.6,login,success\n"
    "E8,2026-03-02 09:10:00,sara,10.0.0.6,login,success\n"
)
NORMAL_ROWS = (
    "E1,2026-03-02 09:00:00,ali,10.0.0.5,login,success\n"
    "E2,2026-03-02 09:10:00,sara,10.0.0.6,login,success\n"
)


def run_tool(input_text):
    """Run the whole tool on a temporary CSV; return (code, text, alert rows)."""
    with tempfile.TemporaryDirectory() as folder:
        source = os.path.join(folder, "logs.csv")
        target = os.path.join(folder, "alerts.csv")
        with open(source, "w", newline="", encoding="utf-8") as f:
            f.write(input_text)
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = main(["--input", source, "--output", target])
        with open(target, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        return code, buffer.getvalue().replace(target, "<alerts file>"), rows


class TestWholePipeline(unittest.TestCase):
    def test_suspicious_logs_produce_both_alerts_and_a_rejected_row(self):
        code, out, rows = run_tool(HEADER + SUSPICIOUS_ROWS)
        self.assertEqual(code, 0)
        self.assertIn("Valid events: 7", out)
        self.assertIn("Rejected rows: 1", out)
        self.assertIn("Alerts generated: 2", out)
        self.assertEqual([r["alert_id"] for r in rows], ["A0001", "A0002"])
        self.assertEqual(rows[0]["rule_name"], "R1 Repeated failed logins")
        self.assertEqual(rows[1]["rule_name"], "R2 Success after failures")

    def test_normal_logs_produce_no_alerts(self):
        code, out, rows = run_tool(HEADER + NORMAL_ROWS)
        self.assertEqual(code, 0)
        self.assertIn("Alerts generated: 0", out)
        self.assertEqual(rows, [])

    def test_same_input_gives_identical_output(self):
        first = run_tool(HEADER + SUSPICIOUS_ROWS)
        second = run_tool(HEADER + SUSPICIOUS_ROWS)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()