"""Recompute the public summary using only the Python standard library."""

import argparse
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import ALL, DEFAULT_SEED, LAYERS, ROOT, cases, decide


def permit_totals():
    permits = exact = by_parcel = both = combinations = 0
    with (ROOT / "data" / "permit_frequency.csv").open(
        newline="", encoding="utf-8"
    ) as source:
        for row in csv.DictReader(source):
            identifiers = int(row["permits"])
            inspections = int(row["same_permit_inspections"])
            nearby = int(row["same_parcel_inspections"])
            reviews = int(row["linked_reviews"])
            if not (identifiers > 0 and nearby >= inspections >= 0 and reviews >= 0):
                raise ValueError("Invalid frequency group")
            permits += identifiers
            by_parcel += nearby * identifiers
            exact += inspections * identifiers
            if inspections and reviews:
                both += identifiers
                combinations += inspections * reviews * identifiers
    return {
        "issued_permit_numbers": permits,
        "parcel_pairs": by_parcel,
        "same_permit_pairs": exact,
        "different_permit_pairs": by_parcel - exact,
        "permits_with_both_streams": both,
        "ungrouped_review_inspection_pairs": combinations,
    }


def score(records, mask=ALL, limit=None):
    """Count correct labels, correct values, and fully supported responses."""
    label = value = supported = inputs = 0
    for case in records:
        rows = case["rows"]
        if limit is not None:
            rows = sorted(rows, key=lambda r: -r["issued"])[:limit]
        actual = decide(case["request"], rows, mask)
        expected = case["expected"]
        inputs += 1
        label += actual[0] == expected[0]
        value += actual[:2] == expected[:2]
        supported += actual == expected
    return dict(
        inputs=inputs, label_correct=label, label_and_value=value,
        with_sources=supported,
    )


def factorial(records):
    all_scores = [score(records, m) for m in range(ALL + 1)]
    output = {}
    for j, (key, _, _) in enumerate(LAYERS):
        bit = 1 << j
        changes = [
            all_scores[m | bit]["with_sources"] - s["with_sources"]
            for m, s in enumerate(all_scores) if not m & bit
        ]
        output[key] = {
            "missed_when_omitted": len(records) - all_scores[ALL ^ bit]["with_sources"],
            "improved": sum(z > 0 for z in changes),
            "unchanged": changes.count(0),
            "worsened": sum(z < 0 for z in changes),
        }
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--all", action="store_true", help="evaluate every rule subset")
    args = parser.parse_args()
    records = list(cases(args.seed))
    report = {
        "public_counts": permit_totals(),
        "complete_policy": score(records),
        "without_role": score(records, ALL ^ 4),
        "newest_only": score(records, limit=1),
        "newest_two": score(records, limit=2),
    }
    if args.all:
        report["factorial"] = factorial(records)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
