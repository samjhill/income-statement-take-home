# Income statement architecture

**Implementation status.** The ledger loader and [independent audit](VERIFICATION.md) are implemented and tested. The [reporting engine, routes and page](ENGINE.md) share one calculation. The monthly net results and Q1 account contributions have been checked against the original journal lines.

[Product principles](../SOUL.md) · [Engineering workflow](../AGENTS.md) · [Claude guidance](../CLAUDE.md)

## Walkthrough 1 · From dates to a result

Start with March 2, 2026. A customer bought $15,000 of products and received a $150 discount. The direct cost was $6,012.45. What did the business earn that day?

```mermaid
flowchart TD
    L["ledger.json · original records"] --> V["ledger.py · validate and parse once"]
    V --> D["Typed ledger and account lookup"]
    U["Date form or API request"] --> R["app.py · validate calendar dates"]
    D --> E["statement.py · calculate period activity"]
    R --> E
    E --> S["One structured income statement"]
    S --> H["Jinja page · summary and account table"]
    S --> J["JSON · exact decimal strings"]
    V -->|Invalid records| X["Stop loading and identify the error"]
    R -->|Invalid range| Y["Explain input error · HTTP 400"]
```

The two Flask routes call the same Python function directly. A server-rendered page needs no second HTTP request. A static ledger fits in memory, so a database adds setup without helping this exercise. The calculation accepts data and dates, with no dependency on Flask, files or HTML. This also gives the interviewer a small unit to extend during pairing.

| Boundary | Responsibility |
| --- | --- |
| ledger.py | Parse date-only values and Decimal amounts from strings. Build an account lookup keyed by the original account number string. |
| models.py | Represent accounts, journal lines, entries, account activity, sections and the statement as dataclasses. |
| statement.py | Select entries, aggregate signed activity and build subtotals. Keep these steps separable for future period comparisons. |
| app.py | Validate requests, call the engine and format the response for HTML or JSON. |
| templates/index.html and static assets | Explain and display the result. No financial calculations in the browser. |

## Walkthrough 2 · Read the journal lines

```mermaid
flowchart LR
    S["JE-016 · March 2 sale"] --> A["Receivable debit $14,850"]
    A --> B["Balance sheet only"]
    S --> C["Sales credit $15,000"]
    S --> D["Discount debit $150"]
    C --> R["Revenue $14,850"]
    D --> R
    K["JE-017 · cost of sale"] --> I["Inventory credit $6,012.45"]
    I --> B
    K --> G["Cost debit $6,012.45"]
    R --> P["Gross profit $8,837.55"]
    G --> P
```

JE-016 balances because $14,850 plus $150 equals $15,000. Only sales and the discount affect revenue. JE-017 reduces inventory and records the cost once. No other posted activity affects income that day, so **net income is $8,837.55**. Use the same start and end date to demonstrate both boundaries.

## Accounting rules

1. Validate the entire ledger before filtering. Require unique account numbers and entry IDs, known account references and classifications, valid dates and statuses, and at least two lines per entry. Check nonnegative amounts with cent precision, one nonzero side per line and equal total debits and credits. Identify offending records instead of silently dropping them.
2. Include only posted entries with start ≤ accounting date ≤ end. Dates have no time zone. Scan all entries even when the source is out of order. Keep historical activity on inactive accounts.
3. Exclude asset, liability and equity lines from the report. For revenue use credits less debits. For expenses use debits less credits. Preserve signs, including refunds and vendor credits.
4. Group by subtype. Both operating and contra revenue belong in revenue. A discount already carries a negative sign. Never subtract it twice. Keep cost of goods sold, operating expenses and other income separate.
5. Calculate the three derived results below. Keep full Decimal precision through serialization.

| Result | Calculation |
| --- | --- |
| Gross profit | Revenue less cost of goods sold |
| Operating income | Gross profit less operating expenses |
| Net income | Operating income plus other income |

## Request and presentation decisions

- **Page** — Open `/` with Q1 2026 selected. A submitted form keeps the dates in the URL. Show invalid input beside the controls.
- **API** — `GET /income-statement?start=YYYY-MM-DD&end=YYYY-MM-DD` requires both dates. Missing, impossible, malformed or reversed dates return 400 with an actionable message. A valid empty period returns 200 with zero totals.
- **Response** — Include company, currency, inclusive dates, ordered sections, account numbers and names, signed amounts, subtotals and the three derived results. Serialize amounts as two-place decimal strings without currency symbols. Keep every income-statement account in account-number order, including zero activity, so periods are comparable.
- **Page hierarchy** — Show period, currency and profit or loss first. Explain the arithmetic in a sentence, then show the full statement with right-aligned values and parentheses for negatives. Define unfamiliar terms inline. For an empty period, distinguish no activity from activity that nets to zero.
- **Optional visual** — If time permits, illustrate the steps from revenue to net income with labeled bars sharing a zero baseline. Use the same statement values and keep the exact table available. A chart must handle a loss or a negative expense.

## Walkthrough 3 · Prove the result independently

First check the original source. Of 25 journal entries, 23 are dated in Q1. Exclude two void entries (009 and 025) and one draft (019). Of the 20 posted entries, 004 and 013 affect only the balance sheet. That leaves 18 entries contributing to Q1 income.

For a separate check, add credits less debits across **all** qualifying revenue and expense lines, without using sections or the engine's sign helpers. Compare that result with the sum of three independently calculated months. Agreement alone cannot detect a shared filtering mistake, so check individual dates too.

| USD | January | February | March | Q1 2026 |
| --- | ---: | ---: | ---: | ---: |
| Revenue | 13,450.75 | 8,549.75 | 15,850.00 | 37,850.50 |
| Cost of goods sold | 4,980.30 | 3,280.00 | 6,012.45 | 14,272.75 |
| Gross profit | 8,470.45 | 5,269.75 | 9,837.55 | 23,577.75 |
| Operating expenses | 30,000.10 | 18,500.00 | 19,599.97 | 68,100.07 |
| Operating income | (21,529.65) | (13,230.25) | (9,762.42) | (44,522.32) |
| Other income | 0.00 | 0.00 | 42.18 | 42.18 |
| **Net income** | **(21,529.65)** | **(13,230.25)** | **(9,720.24)** | **(44,480.14)** |

### Cases that can expose a plausible but wrong report

| Source | Expected observation |
| --- | --- |
| JE-004, 005, 014, 021 | Billing $12,000 creates deferred revenue. Only three $1,000 recognition entries count in Q1. |
| JE-007 and 008 | January includes all $9,000 of recorded rent and $2,500.10 of legacy marketing. Spreading rent would preserve Q1 but break January. |
| JE-009 and 010 | February 3 includes the $8,200 sale once. |
| JE-012 and 013 | The return reduces revenue by $650.25. Collecting a prior invoice earns nothing new. |
| JE-018 and 020 | Software costs $1,199.97 less a $100 credit. March 20 alone has negative expense and positive net income. |
| JE-001, 007, 021–024 | Include January 1 and March 31. Exclude December and April for Q1. |

These checks test internal consistency and interpretation of the supplied records. They cannot establish that the underlying business events occurred or that the source is complete.
