import argparse
import csv
import os
import statistics
import tempfile
import time

from src.generate_logs import HEADER, generate_rows
from src.parser import load_events


def make_file(path, rows, seed=42):
    """Write `rows` synthetic log rows to a CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(HEADER)
        writer.writerows(generate_rows(rows, seed))


def time_load(path, repeats):
    """Return (median seconds, valid events, rejected rows) for load_events."""
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        events, errors = load_events(path)
        times.append(time.perf_counter() - start)
    return statistics.median(times), len(events), len(errors)


def run_benchmark(sizes, repeats):
    """Return a list of (rows, valid, rejected, median_seconds)."""
    results = []
    with tempfile.TemporaryDirectory() as folder:
        for size in sizes:
            path = os.path.join(folder, "bench_%d.csv" % size)
            make_file(path, size)
            seconds, valid, rejected = time_load(path, repeats)
            results.append((size, valid, rejected, seconds))
    return results


def main(argv=None):
    cli = argparse.ArgumentParser(
        description="Measure how long parsing and validation take.")
    cli.add_argument("--sizes", type=int, nargs="+",
                     default=[1000, 10000, 100000],
                     help="numbers of rows to test")
    cli.add_argument("--repeats", type=int, default=5,
                     help="how many times each size is timed")
    cli.add_argument("--output", help="optional CSV file to save the results")
    args = cli.parse_args(argv)

    if args.repeats < 1 or any(size < 1 for size in args.sizes):
        print("Error: --repeats and --sizes must be at least 1")
        return 1

    results = run_benchmark(args.sizes, args.repeats)

    print("%10s %10s %10s %16s" % ("rows", "valid", "rejected", "median_seconds"))
    for size, valid, rejected, seconds in results:
        print("%10d %10d %10d %16.4f" % (size, valid, rejected, seconds))

    if args.output:
        with open(args.output, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["rows", "valid_events", "rejected_rows",
                             "median_seconds", "repeats"])
            for size, valid, rejected, seconds in results:
                writer.writerow([size, valid, rejected,
                                 round(seconds, 4), args.repeats])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())