import json
from datetime import date
from decimal import Decimal
from hashlib import sha256

import pytest

from ledger import SOURCE, load_ledger, validate


def test_original_snapshot():
    assert sha256(SOURCE.read_bytes()).hexdigest() == (
        "951f1a4f255b3a6690ff5a56d9f29b5f180f45e638d4f107ce115f8cb69147db"
    )
    ledger = load_ledger()
    assert len(ledger.accounts) == 15
    assert len(ledger.entries) == 25
    assert sum(len(e.lines) for e in ledger.entries) == 51
    assert ledger.accounts["6300"].is_active is False
    assert ledger.entries[1].date == date(2026, 1, 5)
    assert ledger.entries[1].lines[0].debit == Decimal("12450.75")


@pytest.mark.parametrize("path, replacement, error", [
    ("accounts.1.number", "1000", "duplicate account"),
    ("accounts.0.type", "unknown", "classification"),
    ("accounts.0.subtype", "cogs", "classification"),
    ("accounts.0.is_active", "false", "is_active"),
    ("journal_entries.1.id", "JE-001", "duplicate entry"),
    ("journal_entries.0.date", "2026-02-29", "JE-001: invalid date"),
    ("journal_entries.0.date", "20260101", "invalid date"),
    ("journal_entries.0.status", "pending", "unknown status"),
    ("journal_entries.0.lines", [{}], "at least two"),
    ("journal_entries.0.lines.0.account", "9999", "unknown account"),
    ("journal_entries.0.lines.0.credit", "0.01", "exactly one"),
    ("journal_entries.0.lines.0.debit", "0.00", "exactly one"),
    ("journal_entries.0.lines.0.debit", "5000.01", "JE-001: unbalanced by 1 cent"),
    ("journal_entries.8.lines.0.debit", "8200.01", "JE-009: unbalanced"),
    ("journal_entries.18.lines.0.account", "9999", "JE-019 line 1: unknown"),
    ("journal_entries", None, "journal_entries"),
    ("currency", "EUR", "USD"),
])
def test_invalid_record(path, replacement, error):
    # Corrupt one field in a fresh in-memory copy, never the source file.
    data = json.loads(SOURCE.read_text())
    record = data
    *parents, key = path.split(".")
    for part in parents:
        record = record[int(part) if part.isdigit() else part]
    record[key] = replacement
    with pytest.raises(ValueError, match=error):
        validate(data)


@pytest.mark.parametrize("amount", [5000.0, "-5000.00", "5000.001", "NaN", "5e3", ""])
def test_invalid_money(amount):
    data = json.loads(SOURCE.read_text())
    data["journal_entries"][0]["lines"][0]["debit"] = amount
    with pytest.raises(ValueError, match="JE-001 line 1: .*debit"):
        validate(data)
