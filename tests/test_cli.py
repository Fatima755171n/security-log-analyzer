import contextlib
import io
import os
import tempfile
import unittest

from src.main import main

HEADER = "event_id,timestamp,username,source_ip,event_type,status\n"
ROWS = ("E1,2026-03-02 08:00:00,ali,10.0.0.1,login,success\n"
        "E2,not-a-date,sara,10.0.0.2,login,success\n")


def run_cli(args):
    """Run the command-line tool and return (exit_code, printed_text)."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        code = main(args)
    return code, buffer.getvalue()


class TestCli(unittest.TestCase):
    def setUp(self):
        f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="")
        f.write(HEADER + ROWS)
        f.close()
        self.path = f.name
        self.addCleanup(os.remove, self.path)

    def test_summary_counts(self):
        code, out = run_cli(["--input", self.path])
        self.assertEqual(code, 0)
        self.assertIn("Events read: 2", out)
        self.assertIn("Valid events: 1", out)
        self.assertIn("Rejected rows: 1", out)

    def test_rejected_row_is_listed_with_line_number(self):
        _, out = run_cli(["--input", self.path])
        self.assertIn("line 3 - invalid timestamp: not-a-date", out)

    def test_missing_file_gives_error_code(self):
        code, out = run_cli(["--input", "no_such_file.csv"])
        self.assertEqual(code, 1)
        self.assertIn("file not found", out)

    def test_missing_argument_exits(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                main([])


if __name__ == "__main__":
    unittest.main()