"""Cross-check every row with raw lines, and all seven totals with hand calculations."""
import json
from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from ledger import SOURCE, load_ledger
from reconcile import PERIODS, audit
from statement import calculate

RAW = json.loads(SOURCE.read_text())
LEDGER = load_ledger()
GROUPS = {
    "revenue": ["4000", "4100", "4900"],
    "cogs": ["5000"],
    "operating_expenses": ["6000", "6100", "6200", "6300"],
    "other_income": ["7000"],
}


def report(start, end):
    return calculate(LEDGER, date.fromisoformat(start), date.fromisoformat(end))


@pytest.mark.parametrize("period, expected", [
    # Revenue, COGS, gross profit, operating expense, operating income, interest, net
    ("January", "13450.75 4980.30 8470.45 30000.10 -21529.65 0.00 -21529.65"),
    ("February", "8549.75 3280.00 5269.75 18500.00 -13230.25 0.00 -13230.25"),
    ("March", "15850.00 6012.45 9837.55 19599.97 -9762.42 42.18 -9720.24"),
    ("Q1", "37850.50 14272.75 23577.75 68100.07 -44522.32 42.18 -44480.14"),
])
def test_hand_totals(period, expected):
    result = report(*PERIODS[period])
    s = result.sections
    actual = [s["revenue"].subtotal, s["cogs"].subtotal, result.gross_profit,
              s["operating_expenses"].subtotal, result.operating_income,
              s["other_income"].subtotal, result.net_income]
    assert actual == list(map(Decimal, expected.split()))


def test_every_distinct_window_against_raw_journal():
    # With date-only activity, every nonempty interval selects a consecutive
    # slice of the distinct journal dates. Include draft and void dates too.
    days = sorted({entry["date"] for entry in RAW["journal_entries"]})
    for i, start in enumerate(days):
        for end in days[i:]:
            result = report(start, end)
            net, other, _, activity = audit(RAW, start, end)
            assert result.has_activity == bool(activity)
            assert result.net_income == net == other, (start, end)
            assert list(result.sections) == list(GROUPS)
            totals = {}
            for key, numbers in GROUPS.items():
                sign = -1 if key in ("cogs", "operating_expenses") else 1
                section = result.sections[key]
                expected = [(n, sign * activity[n]) for n in numbers]
                assert [(r.number, r.amount) for r in section.accounts] == expected, (start, end, key)
                for row in section.accounts:
                    check_postings(row, start, end, sign)
                totals[key] = sum(value for _, value in expected)
                assert section.subtotal == totals[key]
            assert result.gross_profit == net + totals["operating_expenses"] - totals["other_income"]
            assert result.operating_income == net - totals["other_income"]


def test_empty_reversed_and_unsorted():
    empty = report("2026-05-01", "2026-05-02")
    assert not empty.has_activity and empty.net_income == 0
    assert all(s.subtotal == 0 for s in empty.sections.values())
    with pytest.raises(ValueError):
        report("2026-02-01", "2026-01-01")
    dates = list(map(date.fromisoformat, PERIODS["Q1"]))
    shuffled = replace(LEDGER, entries=tuple(reversed(LEDGER.entries)))
    assert calculate(shuffled, *dates) == calculate(LEDGER, *dates)


def check_postings(row, start, end, sign):
    """Trace each disclosure to raw lines without using the engine's filters."""
    expected = []
    for entry in RAW["journal_entries"]:
        if entry["status"] == "posted" and start <= entry["date"] <= end:
            for line in entry["lines"]:
                if line["account"] == row.number:
                    amount = sign * (Decimal(line["credit"]) - Decimal(line["debit"]))
                    expected.append((entry["date"], entry["id"], entry["memo"], amount))
    actual = [(p.date, p.entry_id, p.memo, p.amount) for p in row.postings]
    assert actual == sorted(expected, key=lambda item: item[:2])
    assert sum(p.amount for p in row.postings) == row.amount
