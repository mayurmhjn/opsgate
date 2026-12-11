import csv


def load_rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def main():
    rows = load_rows("data.csv")
    total = sum(float(r["amount"]) for r in rows)
    print(f"{len(rows)} rows, total {total:.2f}")


if __name__ == "__main__":
    main()
