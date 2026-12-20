import contextlib
import io
import os
import tempfile
import unittest

from src.generate_logs import generate_rows
from src.generate_logs import main as generate_main
from src.parser import load_events


def quiet_main(args):
    """Run the generator without printing to the screen."""
    with contextlib.redirect_stdout(io.StringIO()):
        return generate_main(args)


class TestGenerator(unittest.TestCase):
    def test_same_seed_gives_same_rows(self):
        self.assertEqual(list(generate_rows(200, seed=7)),
                         list(generate_rows(200, seed=7)))

    def test_different_seed_gives_different_rows(self):
        self.assertNotEqual(list(generate_rows(200, seed=1)),
                            list(generate_rows(200, seed=2)))

    def test_row_count(self):
        self.assertEqual(len(list(generate_rows(50))), 50)

    def test_generated_file_is_fully_valid(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "generated.csv")
            self.assertEqual(quiet_main(["--rows", "300", "--output", path]), 0)
            events, errors = load_events(path)
        self.assertEqual(len(events), 300)
        self.assertEqual(errors, [])

    def test_zero_rows_is_an_error(self):
        self.assertEqual(quiet_main(["--rows", "0", "--output", "unused.csv"]), 1)


if __name__ == "__main__":
    unittest.main()