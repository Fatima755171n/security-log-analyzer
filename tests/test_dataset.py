import csv
import os
import unittest

from src.parser import load_events

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
LOGS = os.path.join(DATA, "synthetic_logs.csv")
LABELS = os.path.join(DATA, "expected_labels.csv")
ALLOWED_LABELS = {"normal", "malformed", "boundary", "suspicious"}


def read_labels():
    """Return {event_id: label} from the expected labels file."""
    with open(LABELS, newline="", encoding="utf-8") as f:
        return {row["event_id"]: row["label"] for row in csv.DictReader(f)}


class TestDataset(unittest.TestCase):
    def test_every_row_has_a_label(self):
        with open(LOGS, newline="", encoding="utf-8") as f:
            log_ids = [row["event_id"] for row in csv.DictReader(f)]
        self.assertEqual(sorted(log_ids), sorted(read_labels()))

    def test_labels_are_allowed_values(self):
        self.assertTrue(set(read_labels().values()) <= ALLOWED_LABELS)

    def test_valid_rows_match_non_malformed_labels(self):
        events, _ = load_events(LOGS)
        parsed_ids = {e["event_id"] for e in events}
        expected_ids = {i for i, label in read_labels().items()
                        if label != "malformed"}
        self.assertEqual(parsed_ids, expected_ids)

    def test_malformed_count_matches_labels(self):
        _, errors = load_events(LOGS)
        malformed = [i for i, label in read_labels().items()
                     if label == "malformed"]
        self.assertEqual(len(errors), len(malformed))


if __name__ == "__main__":
    unittest.main()