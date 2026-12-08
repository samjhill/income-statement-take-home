# Interview walkthrough · From dates to net income

[Run locally](../README.md) · [Architecture diagrams](ARCHITECTURE.md) · [Independent arithmetic](VERIFICATION.md)

## 1. Start with the business question

Open [Q1](http://127.0.0.1:5057/). How can a company with positive gross profit lose money? After paying direct costs, Northwind had $23,577.75 left. Salaries alone were $55,500.

| Statement line | Q1 USD | How to reproduce it |
| --- | ---: | --- |
| Revenue | 37,850.50 | 35,650.75 product sales + 3,000 subscriptions − 800.25 returns and discounts |
| Cost of goods sold | 14,272.75 | 4,980.30 + 3,280 + 6,012.45 |
| Gross profit | 23,577.75 | Revenue − product costs |
| Operating expenses | 68,100.07 | 55,500 salaries + 9,000 rent + 1,099.97 software + 2,500.10 marketing |
| Operating income | (44,522.32) | Gross profit − operating expenses |
| Other income | 42.18 | Interest earned |
| Net income | **(44,480.14)** | Operating income + interest |

## 2. Follow a single transaction

Open [March 20](http://127.0.0.1:5057/?start=2026-03-20&end=2026-03-20) and select **View JSON**. Explain why a day with no sales shows $100 of profit.

1. In [app.py](../app.py), the two endpoints validate calendar dates and call the same function. Equal endpoints select one full accounting day. The ledger was already validated at startup.
2. In [statement.py](../statement.py), open **aggregate**. It scans all entries because the file is unsorted. Only posted entries between the inclusive endpoints qualify. JE-020 debits accounts payable and credits software. Payables are excluded from the income statement.
3. Software is an expense. Its signed amount is debits less credits, so $0 − $100 gives **($100)**. Revenue uses credits less debits. This opposite convention lets ordinary sales and expenses both appear positive.
4. Open **calculate**. It walks the chart in account-number order, keeping zero rows and historical accounts. Each account total is the sum of the [signed postings shown in its disclosure](REPORT.md). The subtype chooses the section. Gross profit is zero. Subtracting a negative $100 expense gives **$100 operating income**. With no other income, net income is also $100.
5. The template displays parentheses. JSON preserves the sign as the string `"-100.00"`. Formatting never feeds back into the calculation.

Try [March 2](http://127.0.0.1:5057/?start=2026-03-02&end=2026-03-02) for the opposite case. A debit to contra revenue already reduces sales. Negating the discount a second time would overstate revenue by $300. The correct result is $15,000 − $150 − $6,012.45 = **$8,837.55**.

## 3. Explain the design choices

- **Exact money.** Values enter as decimal strings. The local Decimal context allows enough digits for the largest line repeated across the whole ledger. This extra scan trades a little work for protection against rounding unusually large valid amounts.
- **Activity versus zero.** A posted line creates an account key even if another line cancels it. An empty activity map means no qualifying lines. Both cases can have zero net income.
- **One calculation.** Grouping happens after aggregation. A comparison feature could call the same function twice and align rows by account number. Neither Flask nor the audit needs to know how to calculate a section.
- **Trade-off.** Each request scans the in-memory ledger and sorts the accounts and their posting lists. This is easy to inspect for 51 lines. A larger ledger might justify indexing by date after measuring the cost.

## 4. Show how we tried to disprove it

Run `python -m pytest -v tests/test_statement.py tests/test_api.py` with the environment active.

The [engine tests](../tests/test_statement.py) use two different references. Four fixed sets of seven results come from the monthly and quarterly hand calculations. Separately, the [raw audit](../reconcile.py) adds credits less debits without using the engine's grouping rules. The test reverses the audit sign only for expense rows and checks account numbers against an explicit section list.

There are 17 distinct journal dates. Every range containing records selects a consecutive slice of those dates. Trying every start and end pair gives 17 × 18 ÷ 2 = **153 windows**. Each checks nine account rows, four subtotals and three derived amounts. Gross profit is reconstructed backwards from audited net income plus operating expenses less interest. Operating income is audited net income less interest.

The [HTTP tests](../tests/test_api.py) compare all 16 displayed amounts to JSON for Q1, a discounted sale, a vendor credit and an empty period. They also try malformed, missing and reversed dates. These checks exercise this snapshot. They cannot prove that an omitted real-world transaction was recorded.
