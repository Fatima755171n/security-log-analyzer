import os
import tempfile
import unittest

from src.parser import load_events

HEADER = "event_id,timestamp,username,source_ip,event_type,status\n"


def write_csv(text):
    """Write text to a temporary CSV file and return its path."""
    f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="")
    f.write(text)
    f.close()
    return f.name


class TestParser(unittest.TestCase):
    def run_parser(self, rows):
        path = write_csv(HEADER + rows)
        self.addCleanup(os.remove, path)
        return load_events(path)

    def test_valid_row(self):
        events, errors = self.run_parser(
            "E1,2026-03-02 08:00:00,ali,10.0.0.1,login,success\n")
        self.assertEqual(len(events), 1)
        self.assertEqual(errors, [])
        self.assertEqual(events[0]["username"], "ali")

    def test_invalid_ip_reported(self):
        events, errors = self.run_parser(
            "E1,2026-03-02 08:00:00,ali,999.1.1.1,login,failure\n")
        self.assertEqual(events, [])
        self.assertIn("invalid IP", errors[0]["reason"])

    def test_invalid_timestamp_reported(self):
        events, errors = self.run_parser(
            "E1,not-a-date,ali,10.0.0.1,login,success\n")
        self.assertEqual(events, [])
        self.assertIn("invalid timestamp", errors[0]["reason"])

    def test_missing_username_reported(self):
        events, errors = self.run_parser(
            "E1,2026-03-02 08:00:00,,10.0.0.1,login,success\n")
        self.assertIn("missing", errors[0]["reason"])

    def test_invalid_status_reported(self):
        events, errors = self.run_parser(
            "E1,2026-03-02 08:00:00,ali,10.0.0.1,login,maybe\n")
        self.assertIn("invalid status", errors[0]["reason"])

    def test_too_few_fields_reported(self):
        events, errors = self.run_parser("E1,2026-03-02 08:00:00,ali\n")
        self.assertEqual(events, [])
        self.assertEqual(len(errors), 1)

    def test_duplicate_event_id_reported(self):
        rows = ("E1,2026-03-02 08:00:00,ali,10.0.0.1,login,success\n"
                "E1,2026-03-02 08:01:00,ali,10.0.0.1,login,success\n")
        events, errors = self.run_parser(rows)
        self.assertEqual(len(events), 1)
        self.assertIn("duplicate", errors[0]["reason"])

    def test_bad_row_does_not_stop_good_rows(self):
        rows = ("E1,bad,ali,10.0.0.1,login,success\n"
                "E2,2026-03-02 08:00:00,sara,10.0.0.2,login,success\n")
        events, errors = self.run_parser(rows)
        self.assertEqual(len(events), 1)
        self.assertEqual(len(errors), 1)

    def test_events_sorted_by_time(self):
        rows = ("E1,2026-03-02 09:00:00,ali,10.0.0.1,login,success\n"
                "E2,2026-03-02 08:00:00,sara,10.0.0.2,login,success\n")
        events, _ = self.run_parser(rows)
        self.assertEqual([e["event_id"] for e in events], ["E2", "E1"])

    def test_header_only_file(self):
        events, errors = self.run_parser("")
        self.assertEqual((events, errors), ([], []))

    def test_missing_header_column_raises(self):
        path = write_csv("event_id,timestamp\nE1,2026-03-02 08:00:00\n")
        self.addCleanup(os.remove, path)
        with self.assertRaises(ValueError):
            load_events(path)


if __name__ == "__main__":
    unittest.main()