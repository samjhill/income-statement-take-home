"""Validate every source record before any reporting filters are applied."""

import json
import re
from datetime import date
from decimal import Decimal
from pathlib import Path

from models import Account, Entry, Ledger, Line

SOURCE = Path(__file__).with_name("ledger.json")
SUBTYPES = {
    "asset": {"balance_sheet"},
    "liability": {"balance_sheet"},
    "equity": {"balance_sheet"},
    "revenue": {"operating_revenue", "contra_revenue", "other_income"},
    "expense": {"cogs", "operating_expense"},
}


def field(record, key, kind, where):
    value = record.get(key) if isinstance(record, dict) else None
    if not isinstance(value, kind) or (kind is str and not value.strip()):
        raise ValueError(f"{where}: missing or invalid {key}")
    return value


def parse_line(raw, accounts, where):
    number = field(raw, "account", str, where)
    if number not in accounts:
        raise ValueError(f"{where}: unknown account {number}")

    def amount(side):
        value = field(raw, side, str, where)
        if not re.fullmatch(r"[0-9]+\.[0-9]{2}", value):
            raise ValueError(f"{where}: invalid {side} amount {value!r}")
        return Decimal(value)

    debit, credit = amount("debit"), amount("credit")
    if bool(debit) == bool(credit):
        raise ValueError(f"{where}: exactly one side must be positive")
    return Line(number, debit, credit)


def parse_entry(raw, accounts, index):
    entry_id = field(raw, "id", str, f"entry {index}")
    status = field(raw, "status", str, entry_id)
    if status not in {"posted", "draft", "void"}:
        raise ValueError(f"{entry_id}: unknown status {status}")
    day = field(raw, "date", str, entry_id)
    try:
        parsed = date.fromisoformat(day)
        if parsed.isoformat() != day:
            raise ValueError
    except ValueError:
        raise ValueError(f"{entry_id}: invalid date {day}") from None

    rows = field(raw, "lines", list, entry_id)
    if len(rows) < 2:
        raise ValueError(f"{entry_id}: expected at least two lines")
    lines = tuple(parse_line(row, accounts, f"{entry_id} line {i}")
                  for i, row in enumerate(rows, 1))
    # Integer cents keep the balance check exact even beyond Decimal context precision.
    debits = sum(int(row["debit"].replace(".", "")) for row in rows)
    credits = sum(int(row["credit"].replace(".", "")) for row in rows)
    if debits != credits:
        raise ValueError(f"{entry_id}: unbalanced by {debits - credits} cents (debit minus credit)")
    memo = raw.get("memo", "")
    if not isinstance(memo, str):
        raise ValueError(f"{entry_id}: invalid memo")
    return Entry(entry_id, parsed, status, memo, lines)


def validate(data):
    company = field(data, "company", str, "ledger")
    currency = field(data, "currency", str, "ledger")
    if currency != "USD":
        raise ValueError("ledger: only USD is supported")
    accounts = {}
    for i, row in enumerate(field(data, "accounts", list, "ledger"), 1):
        number = field(row, "number", str, f"account {i}")
        if number in accounts:
            raise ValueError(f"duplicate account {number}")
        kind = field(row, "type", str, number)
        subtype = field(row, "subtype", str, number)
        if subtype not in SUBTYPES.get(kind, set()):
            raise ValueError(f"{number}: incompatible classification {kind}/{subtype}")
        accounts[number] = Account(number, field(row, "name", str, number), kind,
                                   subtype, field(row, "is_active", bool, number))
    if not accounts:
        raise ValueError("ledger: empty chart of accounts")

    entries = {}
    for i, row in enumerate(field(data, "journal_entries", list, "ledger"), 1):
        entry = parse_entry(row, accounts, i)
        if entry.id in entries:
            raise ValueError(f"duplicate entry {entry.id}")
        entries[entry.id] = entry
    return Ledger(company, currency, accounts, tuple(entries.values()))


def load_ledger(path=SOURCE):
    return validate(json.loads(Path(path).read_text(encoding="utf-8")))
