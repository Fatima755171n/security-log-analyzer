import csv


def load_rows(path):
    """Read the CSV file and return a list of rows (dictionaries)."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    rows = load_rows("data/synthetic_logs.csv")
    print(len(rows), "rows read")
    print(rows[0])