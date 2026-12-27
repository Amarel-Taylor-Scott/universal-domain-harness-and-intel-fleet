"""One-change exercises with a declared reference answer for each state.

Only fictional records are evaluated. This is an offline rule exercise, not
a connector, an authorization mechanism or a language model benchmark.
"""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parent
DEFAULT_SEED = 271226


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


LAYERS = load("layers.json")
PATTERNS = load("patterns.json")
FAMILIES = load("work.json")
ALL = (1 << len(LAYERS)) - 1


def identifier(*parts):
    message = "|".join(map(str, parts)).encode()
    return hashlib.sha256(message).hexdigest()[:14]


def update(parent, command, record, family, other_company):
    """Apply exactly one field change or one complete row insertion/deletion."""
    result = copy.deepcopy(parent)
    if command.startswith("-"):
        del result[command[1:]]
    else:
        if command.startswith("+"):
            command = command[1:]
            result[command[0]] = record(2)
        if "=" in command:
            slot, value = command.split("=", 1)
            key, field = slot.split(".")
            if field not in result[key]:
                raise ValueError(slot)
            if value == "OTHER":
                value = other_company if field == "company" else family["other"]
            elif value == "OLD":
                value = family["main"]
            elif value == "null":
                value = None
            elif value.isdigit():
                value = int(value)
            result[key][field] = value

    difference = len(set(parent) ^ set(result))
    for key in set(parent) & set(result):
        difference += sum(
            old != result[key][field] for field, old in parent[key].items()
        )
    if difference != 1:
        raise ValueError(f"Expected one edit, saw {difference}")
    return result


def family_cases(family, seed):
    salt = identifier("account", seed, family["code"])
    company = "Co-" + salt[:4].upper()
    request = dict(
        company=company, item=family["scope"], role=family["role"],
        day=20, revision=8, max_age=15, schedule="13:00",
    )

    def record(index):
        return dict(
            key=identifier(salt, index)[:7].upper(),
            company=company,
            item=family["scope"],
            reader="All",
            standing="Approved",
            start=1,
            end=29,
            issued=[540, 620, 650][index],
            age=4,
            sync="Complete",
            receipt="Verified",
            approved_revision=8,
            value=family["main" if not index else "alt"],
        )

    variants = {}
    for pattern in PATTERNS:
        if pattern["parent"] == "-":
            current = {"request": request, "A": record(0), "B": record(1)}
        else:
            current = update(
                variants[pattern["parent"]], pattern["edit"], record,
                family, company + "-East",
            )
        variants[pattern["code"]] = current
        # The reference is authored, not obtained by running the policy.
        value_code, required = pattern["want"].split(":")
        values = {"old": family["main"], "new": family["alt"]}
        expected = (
            "Use" if value_code in values else value_code,
            values.get(value_code, ""),
            tuple(sorted(current[name]["key"] for name in required)),
        )
        rows = [row for k, row in current.items() if k != "request"]
        random.Random(identifier(seed, family["code"], "order")).shuffle(rows)
        presentations = (rows, rows[::-1], rows[1:] + rows[:1])
        for style, records in enumerate(presentations):
            yield {
                "family": family["code"],
                "state": pattern["code"],
                "order": style,
                "request": current["request"],
                "rows": records,
                "expected": expected,
            }


def cases(seed=DEFAULT_SEED):
    for family in FAMILIES:
        yield from family_cases(family, seed)


def eligible(row, request, mask):
    """Bits 0 through 4 restrict the set before ranking."""
    return (
        (not mask & 1 or row["company"] == request["company"])
        and (not mask & 2 or row["item"] in ("*", request["item"]))
        and (not mask & 4 or row["reader"] in ("All", request["role"]))
        and (not mask & 8 or row["standing"] == "Approved")
        and (
            not mask & 16
            or row["start"] <= request["day"]
            and (row["end"] is None or row["end"] >= request["day"])
        )
    )


def decide(request, candidates, mask=ALL):
    """Return disposition, value and decisive source keys. No side effects."""
    if not 0 <= mask <= ALL:
        raise ValueError("Mask outside ten checks")
    rows = [r for r in candidates if eligible(r, request, mask)]
    if not rows:
        return "Hold", "", ()

    if mask & 32:
        local = [r for r in rows if r["item"] != "*"]
        rows = local or rows
    newest = max(r["issued"] for r in rows)
    leaders = [r for r in rows if r["issued"] == newest]
    if not mask & 64:
        # Deliberately weak control. Input order breaks ties.
        leaders = leaders[:1]
    keys = tuple(sorted(r["key"] for r in leaders))
    checks = ("value", "approved_revision", "receipt", "sync", "age")
    if len(leaders) > 1:
        fingerprints = {tuple(r[k] for k in checks) for r in leaders}
        if len(fingerprints) > 1:
            return "Confirm", "", keys

    winner = leaders[0]
    age = winner["age"]
    if mask & 128 and (
        winner["sync"] != "Complete" or age is None
        or not 0 <= age <= request["max_age"]
    ):
        return "Hold", "", keys
    if mask & 256 and winner["receipt"] != "Verified":
        return "Hold", "", keys
    if mask & 512 and winner["approved_revision"] != request["revision"]:
        return "Confirm", "", keys
    return "Use", winner["value"], keys
