import argparse
import csv
import random
from datetime import datetime, timedelta

HEADER = ["event_id", "timestamp", "username", "source_ip",
          "event_type", "status"]
START = datetime(2026, 3, 2, 8, 0, 0)


def generate_rows(count, seed=42):
    """Yield `count` log rows. The same seed always gives the same rows."""
    rng = random.Random(seed)
    users = ["user%03d" % i for i in range(1, 201)]
    ips = ["10.0.0.%d" % i for i in range(1, 201)]
    moment = START
    for number in range(1, count + 1):
        moment += timedelta(seconds=rng.randint(1, 30))
        index = rng.randrange(200)
        event_type = "login" if rng.random() < 0.7 else "logout"
        if event_type == "login" and rng.random() < 0.08:
            status = "failure"
        else:
            status = "success"
        yield ["G%06d" % number, moment.strftime("%Y-%m-%d %H:%M:%S"),
               users[index], ips[index], event_type, status]


def main(argv=None):
    cli = argparse.ArgumentParser(
        description="Generate synthetic login logs for performance tests.")
    cli.add_argument("--rows", type=int, required=True,
                     help="number of rows to generate")
    cli.add_argument("--output", required=True, help="path of the CSV to write")
    cli.add_argument("--seed", type=int, default=42,
                     help="random seed (same seed gives the same file)")
    args = cli.parse_args(argv)

    if args.rows < 1:
        print("Error: --rows must be at least 1")
        return 1

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(HEADER)
        writer.writerows(generate_rows(args.rows, args.seed))
    print("Wrote", args.rows, "rows to", args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())