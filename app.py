"""HTML and JSON adapters for the same income statement."""
from dataclasses import asdict
from datetime import date

from flask import Flask, jsonify, render_template, request

from ledger import load_ledger
from statement import calculate

app = Flask(__name__)
app.json.sort_keys = False
ledger = load_ledger()


@app.template_filter()
def money(value):
    return f"(${abs(value):,.2f})" if value < 0 else f"${value:,.2f}"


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
    return render_template("index.html", start=start, end=end, company=result.company,
                           period=f"{first:%b %-d, %Y} – {last:%b %-d, %Y}", r=result)
