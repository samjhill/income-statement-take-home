"""Benchmarks transcribed from the hand calculation in docs/ARCHITECTURE.md."""

import json
from decimal import Decimal

import pytest

from ledger import SOURCE
from reconcile import PERIODS, audit

RAW = json.loads(SOURCE.read_text())


@pytest.mark.parametrize("period, expected", [
    ("January", "-21529.65"), ("February", "-13230.25"),
    ("March", "-9720.24"), ("Q1", "-44480.14"),
])
def test_both_sides_match_hand_calculation(period, expected):
    income, other, _, _ = audit(RAW, *PERIODS[period])
    assert income == other == Decimal(expected)


def test_q1_population_and_account_contributions():
    net, _, counts, activity = audit(RAW, *PERIODS["Q1"])
    assert counts == {"outside": 2, "void": 2, "draft": 1, "balance_only": 2, "income": 18}
    expected = {
        "4000": "35650.75", "4100": "3000.00", "4900": "-800.25",
        "5000": "-14272.75", "6000": "-55500.00", "6100": "-9000.00",
        "6200": "-1099.97", "6300": "-2500.10", "7000": "42.18",
    }
    assert activity == {key: Decimal(value) for key, value in expected.items()}
    assert sum(activity.values()) == net
    assert sum(audit(RAW, *PERIODS[m])[0] for m in ("January", "February", "March")) == net


@pytest.mark.parametrize("day, expected", [
    ("2026-01-01", "-9000.00"),   # Rent as recorded
    ("2026-01-10", "0.00"),       # Annual billing
    ("2026-01-20", "-2500.10"),   # Inactive marketing account
    ("2026-02-03", "4920.00"),    # Void duplicate excluded
    ("2026-02-14", "-650.25"),    # Return
    ("2026-02-15", "0.00"),       # Collection
    ("2026-03-02", "8837.55"),    # Discount and cost of goods
    ("2026-03-15", "0.00"),       # Draft bonus
    ("2026-03-20", "100.00"),     # Vendor credit
    ("2026-03-31", "-17457.82"),  # Subscription, payroll, interest
    ("2026-05-01", "0.00"),       # No entries
])
def test_single_day(day, expected):
    assert audit(RAW, day, day)[0] == Decimal(expected)
