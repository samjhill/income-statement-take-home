"""One period's financial results, independent of HTTP and file access."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, localcontext

from models import Ledger

ZERO = Decimal("0.00")
SECTION = {
    "operating_revenue": "revenue",
    "contra_revenue": "revenue",
    "cogs": "cogs",
    "operating_expense": "operating_expenses",
    "other_income": "other_income",
}


@dataclass(frozen=True)
class Posting:
    date: str
    entry_id: str
    memo: str
    amount: Decimal


@dataclass(frozen=True)
class Row:
    number: str
    name: str
    amount: Decimal
    postings: tuple[Posting, ...]


@dataclass(frozen=True)
class Section:
    accounts: tuple[Row, ...]
    subtotal: Decimal


@dataclass(frozen=True)
class Statement:
    company: str
    currency: str
    start: str
    end: str
    has_activity: bool
    sections: dict[str, Section]
    gross_profit: Decimal
    operating_income: Decimal
    net_income: Decimal


def aggregate(ledger: Ledger, start: date, end: date):
    """A missing key means no posted activity. A zero can also mean offsetting lines."""
    activity = {}
    for entry in ledger.entries:
        if entry.status != "posted" or not start <= entry.date <= end:
            continue
        for line in entry.lines:
            account = ledger.accounts[line.account]
            if account.type not in {"revenue", "expense"}:
                continue
            # A discount is already a debit to revenue. Never negate it twice.
            delta = (line.credit - line.debit if account.type == "revenue"
                     else line.debit - line.credit)
            posting = Posting(entry.date.isoformat(), entry.id, entry.memo, delta)
            activity.setdefault(line.account, []).append(posting)
    return activity


def calculate(ledger: Ledger, start: date, end: date) -> Statement:
    if start > end:
        raise ValueError("Start date must be on or before end date.")

    # Allow enough digits for even the largest input repeated on every line.
    with localcontext() as ctx:
        lines = [line for entry in ledger.entries for line in entry.lines]
        largest = max((max(line.credit, line.debit).adjusted() for line in lines), default=0)
        ctx.prec = max(ctx.prec, largest + 3 + len(str(len(lines))))
        activity = aggregate(ledger, start, end)
        groups = {key: [] for key in dict.fromkeys(SECTION.values())}
        for number, account in sorted(ledger.accounts.items()):
            if account.subtype == "balance_sheet":
                continue
            postings = sorted(activity.get(number, ()), key=lambda p: (p.date, p.entry_id))
            amount = sum((p.amount for p in postings), ZERO)
            row = Row(number, account.name, amount, tuple(postings))
            groups[SECTION[account.subtype]].append(row)

        sections = {key: Section(tuple(rows), sum((r.amount for r in rows), ZERO))
                    for key, rows in groups.items()}
        gross = sections["revenue"].subtotal - sections["cogs"].subtotal
        operating = gross - sections["operating_expenses"].subtotal
        net = operating + sections["other_income"].subtotal
        return Statement(ledger.company, ledger.currency, start.isoformat(), end.isoformat(),
                         bool(activity), sections, gross, operating, net)
