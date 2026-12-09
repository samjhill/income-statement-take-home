# Northwind Coffee Roasters · Income statement

**[Try the live demo](https://northwind-coffee-report.vercel.app/)** — No sign-in or setup required. Change the dates or open an account to see the transactions behind its total.

[Download the 4:44 walkthrough and captions](https://github.com/samjhill/income-statement-take-home/releases/tag/v1.0.0)

[Generate the monthly CEO videos](video/README.md) · Prebuilt videos play locally without additional setup.

[Submission notes and Q1 result](NOTES.md)

One Flask process serves the page and JSON API. Both call the same [income statement engine](statement.py). See the [interview walkthrough](docs/ENGINE.md) for a guided demo.

For the demo, start with [reading the charts and tracing transactions](docs/REPORT.md).

## Run the app and reproduce the audit

From the repository root on macOS, using Python 3.12 (tested with 3.12.8) and pytest 8.4.2, run

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python reconcile.py
python -m pytest -q
python -m flask --app app run --port 5057
```

Open the [local report](http://127.0.0.1:5057/) or [Q1 JSON](http://127.0.0.1:5057/income-statement?start=2026-01-01&end=2026-03-31). Flask 3.1.2 serves both. The page defaults to Q1 2026. The API requires two inclusive ISO dates and returns HTTP 400 for invalid ranges. Stop the server with Control-C.

The audit itself uses only the Python standard library. Expect a **Q1 2026 net loss of $44,480.14**. The audit checks internal agreement. The tests additionally check the original file fingerprint and independently calculated expectations.

Start with the [verification walkthrough](docs/VERIFICATION.md) to explain the result, then follow the [architecture diagrams](docs/ARCHITECTURE.md) for the reporting path.

[Product principles](SOUL.md) · [Engineering workflow](AGENTS.md) · [Claude guidance](CLAUDE.md)
