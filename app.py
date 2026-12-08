"""HTML and JSON adapters for the same income statement."""
import json
from pathlib import Path
from dataclasses import asdict
from datetime import date

from flask import Flask, jsonify, render_template, request

from ledger import load_ledger
from statement import ZERO, calculate

app = Flask(__name__)
app.json.sort_keys = False
ledger = load_ledger()
scripts = json.loads((Path(app.root_path) / "video/scripts.json").read_text())
# Static briefings only cover reviewed periods. Never imply a custom-range recap.
BRIEFINGS = {
    ("2026-01-01", "2026-01-31"): "January",
    ("2026-02-01", "2026-02-28"): "February",
    ("2026-03-01", "2026-03-31"): "March",
    ("2026-01-01", "2026-03-31"): "March",
}


@app.template_filter()
def money(value):
    return f"(${abs(value):,.2f})" if value < 0 else f"${value:,.2f}"


def chart(items):
    """Position signed bars around a shared zero. Only screen coordinates are rounded."""
    low = min([ZERO] + [value for _, value in items])
    high = max([ZERO] + [value for _, value in items])
    span = high - low or 1
    origin = -low * 100 / span
    return dict(origin=origin, bars=[
        (name, value, origin + min(value, ZERO) * 100 / span, abs(value) * 100 / span)
        for name, value in items
    ])


def calendar_day(value):
    try:
        day = date.fromisoformat(value)
        if day.isoformat() == value:
            return day
    except ValueError:
        pass
    raise ValueError("Enter both dates as YYYY-MM-DD using valid calendar dates.")


@app.get("/")
@app.get("/income-statement")
def report():
    api = request.path == "/income-statement"
    start, end = request.args.get("start", ""), request.args.get("end", "")
    if not api and not request.args:
        start, end = "2026-01-01", "2026-03-31"
    try:
        first, last = calendar_day(start), calendar_day(end)
        result = calculate(ledger, first, last)
    except ValueError as exc:
        if api:
            return jsonify(error=str(exc)), 400
        return render_template("index.html", start=start, end=end, error=str(exc),
                               company=ledger.company), 400
    if api:
        return jsonify(asdict(result))
    sections = result.sections
    profit = chart([("Revenue", sections["revenue"].subtotal),
                    ("Gross profit", result.gross_profit),
                    ("Operating income", result.operating_income),
                    ("Net income", result.net_income)])
    costs = chart([(row.name, row.amount) for row in sections["operating_expenses"].accounts])
    month = BRIEFINGS.get((start, end))
    return render_template("index.html", start=start, end=end, company=result.company,
                           month=month, scenes=scripts.get(month),
                           profit=profit, costs=costs,
                           period=f"{first:%b %-d, %Y} – {last:%b %-d, %Y}", r=result)
