# Northwind Coffee Roasters · Q1 2026

**Net income was −$44,480.14 USD** for January 1 through March 31, 2026. Revenue of $37,850.50 less $14,272.75 in product costs left $23,577.75 in gross profit. Operating expenses totaled $68,100.07. Interest income reduced the loss by $42.18.

## Decisions and assumptions

- Both dates are inclusive. Only posted entries count. Inactive accounts retain their history, including $2,500.10 in legacy marketing. Accounts with no activity stay visible at zero.
- Account type determines the sign and subtype determines the section. Returns and discounts reduce revenue. A $100 vendor credit reduces software expense. Balance-sheet lines never enter the statement.
- The ledger determines timing. January carries all $9,000 of rent. The $12,000 subscription invoice created deferred revenue. Only three $1,000 recognition entries count toward Q1 income.
- Flask loads the small ledger once. HTML and JSON share a single calculation. Money stays in Python Decimal values and travels as two-place strings in JSON.

## How I checked the result

All **62 tests passed**. The source matched Campfire’s JSON byte for byte. All 25 entries balanced. Of 20 posted Q1 entries, two affected only balance-sheet accounts.

A separate audit sums credits less debits on raw income and expense lines. It agrees with the three monthly losses of $21,529.65, $13,230.25 and $9,720.24. Tests compare all nine accounts and their postings across 153 distinct date windows. A January 1 test catches rent spread across months, an error the quarterly total would miss.

## AI use and next step

I used OpenAI Codex for design, implementation, tests, reconciliation, documentation and monthly video scripts. Microsoft Ava narrates the briefings. The first chart scale Codex wrote mixed a float with Decimal when every bar was zero. The empty-period and March 2 page tests caught the crash. Using Decimal zero fixed it, and a regression test covers the scale.

With more time, I’d add a browser test that changes periods, expands Software and verifies the vendor credit against the displayed total.
