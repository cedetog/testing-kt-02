import argparse
import csv
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import mean

SCORES = ("Test1", "Test2", "Test3", "Test4", "Final")
ADDITIONS = [
    {"name": "Aurora Relay", "age": 24, "secretIdentity": "Irene Volkova", "powers": ["Light weaving", "Signal relay"]},
    {"name": "Atlas Ember", "age": 57, "secretIdentity": "Dmitry Orlov", "powers": ["Thermal shields"]},
]


def read_grades(path):
    results, issues = [], []
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, skipinitialspace=True)
        for row in rows:
            line = rows.line_num
            name = f"{row['First name']} {row['Last name']}"
            values = {}
            for field in SCORES:
                try:
                    score = Decimal(row[field])
                    if not score.is_finite() or not 0 <= score <= 100:
                        raise ValueError(f"{score} вне диапазона 0–100")
                    values[field] = score
                except (InvalidOperation, TypeError):
                    issues.append((line, name, field, f"{row[field]!r} не число"))
                except ValueError as error:
                    issues.append((line, name, field, str(error)))
            if len(values) == len(SCORES):
                results.append((name, mean(values.values())))
    return results, issues


def enrich_heroes(source, destination):
    data = json.loads(Path(source).read_text(encoding="utf-8-sig"))
    members = [*data["members"], *ADDITIONS]
    data["members"] = sorted(members, key=lambda member: member["age"])
    Path(destination).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default="grades.csv")
    parser.add_argument("--heroes", default="SuperHero.json")
    parser.add_argument("--output", default="superhero_new.json")
    args = parser.parse_args()
    rows, issues = read_grades(args.csv)
    for name, result in rows:
        print(f"{name}: {result:.2f} / 100")
    for line, name, field, issue in issues:
        print(f"Строка {line}, {name}, {field}: {issue}")
    output = enrich_heroes(args.heroes, args.output)
    print(f"{args.output}: {len(output['members'])} героев")


if __name__ == "__main__":
    main()
