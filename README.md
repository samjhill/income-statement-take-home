# Northwind Coffee Roasters · Income statement

The ledger validator and independent financial checks are ready. The reporting engine, HTTP endpoint and page are still planned.

## Reproduce the audit

From the repository root on macOS, using Python 3.12 (tested with 3.12.8) and pytest 8.4.2, run

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python reconcile.py
python -m pytest -q
```

The audit itself uses only the Python standard library. Expect a **Q1 2026 net loss of $44,480.14**. The audit checks internal agreement. The tests additionally check the original file fingerprint and independently calculated expectations.

Start with the [verification walkthrough](docs/VERIFICATION.md) to explain the result, then follow the [architecture diagrams](docs/ARCHITECTURE.md) for the proposed reporting path.

[Product principles](SOUL.md) · [Engineering workflow](AGENTS.md) · [Claude guidance](CLAUDE.md)
