import argparse

from src.parser import load_events


def main(argv=None):
    cli = argparse.ArgumentParser(
        description="Security Log Analyzer: read login logs and report problems.")
    cli.add_argument("--input", required=True, help="path to the CSV log file")
    args = cli.parse_args(argv)

    try:
        events, errors = load_events(args.input)
    except FileNotFoundError:
        print("Error: file not found:", args.input)
        return 1
    except ValueError as problem:
        print("Error:", problem)
        return 1

    print("Events read:", len(events) + len(errors))
    print("Valid events:", len(events))
    print("Rejected rows:", len(errors))
    for e in errors:
        print("  line", e["line"], "-", e["reason"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())