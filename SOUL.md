# Northwind Coffee Roasters · Product principles

A business owner should be able to answer “Did we earn a profit, and why?” An accountant should be able to follow the same answer back to the books.

## What belongs here

One income statement for a chosen period, delivered as a readable page and a JSON response. The [Campfire brief](https://github.com/Campfire-eng/income-statement-take-home) defines the scope. Leave ledger editing, forecasting, authentication and deployment outside this exercise.

## Promises to the reader

1. **Respect the books.** Report posted activity as recorded. Keep history even when an account is inactive today. Never move a cost to another month to make a trend look smoother.
2. **Make the arithmetic visible.** Show account names, amounts and section totals. Keep cents exact. Someone with the ledger and a calculator should be able to reproduce the result.
3. **Explain the result in everyday language.** Lead with the period, currency and profit or loss. Pair accounting terms with short explanations. “Gross profit” means what remains after the direct cost of goods sold.
4. **Show losses honestly.** Use words and parentheses alongside color. Give zero, a loss and unavailable data distinct presentations. An invalid ledger must never look like a successful zero-income report.
5. **Keep one answer.** The summary, detailed table, any chart and the API must agree for the same dates. A visual should help explain a number and leave its exact value accessible.

## Before adding a feature

- Which question does it help the reader answer?
- Can we trace its output to a journal line or a documented calculation?
- Can the developer explain, test and change it by hand during pairing?

Protect correctness and clarity first. Cut optional presentation work when time runs short.

[Engineering workflow](AGENTS.md) · [Architecture and worked examples](docs/ARCHITECTURE.md)
