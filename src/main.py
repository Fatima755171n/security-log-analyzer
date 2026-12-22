import argparse

from src import rules
from src.alerts import build_alerts, write_alerts
from src.parser import load_events

# Add every new detection rule to this list.
RULES = [rules.detect_repeated_failures,
         rules.detect_success_after_failures,
         rules.detect_privileged_role_change,
         rules.detect_event_volume]

def main(argv=None):
    cli = argparse.ArgumentParser(
        description="Security Log Analyzer: read login logs, "
                    "report problems and raise alerts.")
    cli.add_argument("--input", required=True, help="path to the CSV log file")
    cli.add_argument("--output",
                     help="optional path of a CSV file to save the alerts")
    args = cli.parse_args(argv)

    try:
        events, errors = load_events(args.input)
    except FileNotFoundError:
        print("Error: file not found:", args.input)
        return 1
    except ValueError as problem:
        print("Error:", problem)
        return 1

    raw = []
    for rule in RULES:
        raw.extend(rule(events))
    alerts = build_alerts(raw)

    print("Events read:", len(events) + len(errors))
    print("Valid events:", len(events))
    print("Rejected rows:", len(errors))
    for e in errors:
        print("  line", e["line"], "-", e["reason"])
    print("Alerts generated:", len(alerts))
    for a in alerts:
        print("  %s [%s] %s - %s"
              % (a["alert_id"], a["severity"], a["rule_name"], a["entity"]))

    if args.output:
        write_alerts(args.output, alerts)
        print("Alerts saved to", args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())