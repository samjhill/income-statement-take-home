# Reading the report · A two-minute demo

[Start the server](../README.md) · [Open Q1](http://127.0.0.1:5057/) · [Follow the accounting engine](ENGINE.md)

## Why did the business lose money?

1. Start at the green summary. The business had $23,577.75 left after paying direct product costs. Operating expenses were $68,100.07. The difference was a $44,522.32 operating loss. Interest earned back $42.18, leaving a **$44,480.14 net loss**. The headline uses the word “loss” with a magnitude. The statement shows the same negative number in parentheses.
2. In **From sales to profit**, follow the four results from top to bottom. Each bar is the result at that stage. Adding the bars would count the same money repeatedly. Left of the vertical mark means negative. The two loss bars look almost identical because the interest amount is small. Read their labels for exact cents.
3. In **Operating expenses**, compare the four costs. Salaries alone exceeded gross profit. These expense bars show costs as positive amounts. A credit can push a cost below zero. Each chart has its own scale, so compare lengths within a chart only.
4. Click **Salaries** in Statement details. Three $18,500 postings explain the $55,500 bar. Select January to see only one payroll entry. The quick links cover Q1 2026. Use the date fields for any other period.

## Follow a number to its source

Open **Software** for Q1. Each line includes its accounting date, original journal ID, memo and signed effect on this account.

| Entry | What changed | Effect on software costs |
| --- | --- | ---: |
| JE-018 · March 10 | Software subscriptions | $1,199.97 |
| JE-020 · March 20 | Vendor corrected an overcharge | ($100.00) |
| **Account total** | **Expense after the credit** | **$1,099.97** |

Select [March 20 alone](http://127.0.0.1:5057/?start=2026-03-20&end=2026-03-20). A $100 reduction in expense increases profit by $100. A profitable day can have no sales.

Try [March 2](http://127.0.0.1:5057/?start=2026-03-02&end=2026-03-02). JE-016 appears in Product Revenue and Sales Returns & Discounts. The sale adds $15,000 and the discount subtracts $150. These are separate lines of a single entry. This explains why 18 Q1 income-related entries produce 19 lines. A disclosure shows only the selected account's lines. Use the ID to find the full double entry in [ledger.json](../ledger.json).

## How the interface stays consistent

- [statement.py](../statement.py) creates a signed Posting for each included journal line. It sorts by date and ID, then sums those same postings to build each account row. A zero with offsetting postings retains its history. An unused account shows an empty message.
- [app.py](../app.py) maps the existing report values to bar positions. Each scale includes zero. The negative extent divided by the full range sets the zero marker. An all-zero series has zero-width bars. When the entire period has no qualifying lines, the page omits both charts.
- [The template](../templates/index.html) renders the values as text beside decorative CSS bars. Native details and summary controls work with a click or Tab followed by Enter or Space. Filtering reloads the report with the new dates and collapses the disclosures. No browser-side accounting or extra requests are needed.
- The JSON API now includes a postings array per account. Each item carries date, entry_id, memo and amount. This keeps the demo simple for 51 source lines. A larger ledger could justify requesting details on demand.

## Evidence to show during pairing

Run `python -m pytest -q`. For every account across 153 date windows, the [engine checks](../tests/test_statement.py) independently reconstruct the expected lines from raw JSON, compare the dates, IDs, memos and signed amounts, and verify that the displayed account amount equals the sum. [Page tests](../tests/test_api.py) check disclosures, excluded entries, chart scaling, empty periods and HTML/JSON agreement.

An early chart implementation divided integer zero by one for an all-zero series. That produced a float that could not be added to a Decimal. A single-day sale with no operating expenses exposed it. Using Decimal zero for the scale fixed it, and a regression test protects that case.
