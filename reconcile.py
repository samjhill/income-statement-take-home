"""Independent audit of the supplied snapshot. No application calculation imports."""

import json
from collections import Counter
from decimal import Decimal
from pathlib import Path


def audit(data, start, end):
    """Use validated ISO dates and raw strings to check both sides of the books."""
    types = {a["number"]: a["type"] for a in data["accounts"]}
    counts = Counter()
    activity = Counter()
    income = balance_change = Decimal("0.00")
    for entry in data["journal_entries"]:
        if not start <= entry["date"] <= end:
            counts["outside"] += 1
            continue
        if entry["status"] != "posted":
            counts[entry["status"]] += 1
            continue
        affects_income = False
        for line in entry["lines"]:
            number = line["account"]
            change = Decimal(line["credit"]) - Decimal(line["debit"])
            if types[number] in {"revenue", "expense"}:
                income += change
                activity[number] += change
                affects_income = True
            else:
                balance_change -= change
        counts["income" if affects_income else "balance_only"] += 1
    return income, balance_change, counts, activity


PERIODS = {
    "January": ("2026-01-01", "2026-01-31"),
    "February": ("2026-02-01", "2026-02-28"),
    "March": ("2026-03-01", "2026-03-31"),
    "Q1": ("2026-01-01", "2026-03-31"),
}


if __name__ == "__main__":
    from ledger import SOURCE, validate

    raw = json.loads(SOURCE.read_text(encoding="utf-8"))
    validate(raw)  # Gate only. The calculation reads the original records.
    print("Validated all records. USD, negative amounts reduce income.\n")
    print(f"{'Period':10} {'P&L credits − debits':>22} {'Other debits − credits':>24}")
    totals = {}
    for label, dates in PERIODS.items():
        net, other, counts, activity = audit(raw, *dates)
        print(f"{label:10} {net:22,.2f} {other:24,.2f}")
        if net != other:
            raise SystemExit(f"{label}: sides disagree")
        totals[label] = net
    quarter = totals.pop("Q1")
    if sum(totals.values()) != quarter:
        raise SystemExit("Monthly results disagree with Q1")
    _, _, counts, activity = audit(raw, *PERIODS["Q1"])
    print("\nQ1 entry counts:", dict(counts))
    print("\nQ1 contribution to net income")
    for account in raw["accounts"]:
        number = account["number"]
        if number in activity:
            print(f"{number}  {account['name']:30} {activity[number]:12,.2f}")
    print(f"Q1 net income: {quarter:,.2f} USD")
