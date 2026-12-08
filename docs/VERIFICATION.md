# How to explain the $44,480.14 Q1 loss

[Run the checks](../README.md) · [Monthly hand calculation](ARCHITECTURE.md#walkthrough-3--prove-the-result-independently) · [Journal entries](../ledger.json)

> Northwind earned $37,850.50 after returns and discounts. Direct product costs left $23,577.75 in gross profit. Salaries alone were $55,500. After all operating costs the loss was $44,522.32. Interest reduced it by $42.18.

## 1. Are we looking at the right records?

The [original README at e2579c7](https://github.com/Campfire-eng/income-statement-take-home/blob/e2579c7065dcbeb15e43e1755ef59110f0da614b/README.md#the-data) contains a fenced JSON block. The local file matched that block byte for byte. The snapshot test pins its SHA-256 digest so later edits, even whitespace changes, trigger review. To repeat the comparison from the repository root, run

```sh
curl -fsSL https://raw.githubusercontent.com/Campfire-eng/income-statement-take-home/e2579c7065dcbeb15e43e1755ef59110f0da614b/README.md |
  awk '/^```json$/{p=1;next} /^```$/{p=0} p' | cmp - ledger.json
```

A successful comparison prints nothing and exits with status zero. If it differs, inspect the source before deciding whether to refresh the snapshot.

[ledger.py](../ledger.py) validates 15 accounts, 25 entries and 51 lines before selecting a period. It checks unique identifiers, known accounts, compatible types and subtypes, real calendar dates, allowed statuses and a boolean activity flag. The supplied USD format uses nonnegative strings with exactly two decimal places. Every line must have one positive side, and every entry must have at least two lines with equal total debits and credits. Balance checks use integer cents. Parsed amounts are Decimal values.

Try the [failure tests](../tests/test_ledger.py). They change one field in memory at a time, including a one-cent imbalance in a void entry. An invalid record is identified even if it would later be excluded. A balanced duplicate with a different ID could still pass these checks.

## 2. Which entries count?

```mermaid
flowchart TD
    A["25 validated entries"] --> B["23 dated January 1 through March 31"]
    A --> C["2 outside Q1 · 001 and 024"]
    B --> D["20 posted"]
    B --> E["2 void · 009 and 025"]
    B --> F["1 draft · 019"]
    D --> G["18 affect net income"]
    D --> H["2 balance sheet only · 004 and 013"]
```

Billing a year of service (004) creates a receivable and an obligation to provide service. Only the three $1,000 recognition entries count as Q1 subscription income. Collecting a prior invoice (013) swaps a receivable for cash. Neither transaction earns income on its own.

## 3. Rebuild the result with a calculator

Amounts below show the effect on profit. Parentheses reduce profit. The account numbers match the audit output. Journal references omit the JE- prefix.

| Account | Entries | Arithmetic in USD | Effect |
| --- | --- | --- | ---: |
| 4000 Products | 002, 010, 016 | 12,450.75 + 8,200 + 15,000 | 35,650.75 |
| 4100 Subscriptions | 005, 014, 021 | 3 × 1,000 | 3,000.00 |
| 4900 Returns and discounts | 012, 016 | 650.25 + 150 | (800.25) |
| 5000 Product costs | 003, 011, 017 | 4,980.30 + 3,280 + 6,012.45 | (14,272.75) |
| 6000 Salaries | 006, 015, 022 | 3 × 18,500 | (55,500.00) |
| 6100 Rent | 007 | Full expense on January 1 | (9,000.00) |
| 6200 Software | 018, 020 | 1,199.97 less 100 vendor credit | (1,099.97) |
| 6300 Marketing | 008 | Historical expense on an inactive account | (2,500.10) |
| 7000 Interest | 023 | March 31 interest | 42.18 |
| **Net income** | | **Sum of signed effects** | **(44,480.14)** |

Entry 016 appears twice because it has separate sales and discount lines. Its $14,850 receivable is the balance-sheet counterpart. Counting it as sales again would double count the order.

## 4. Challenge the result

[reconcile.py](../reconcile.py) validates the source, then reads the original strings directly. It bypasses parsed models, statement sections and any future reporting helpers. The [benchmark tests](../tests/test_reconcile.py) compare the output with fixed hand calculations.

| Check | What it catches | What can slip through |
| --- | --- | --- |
| Sum credits less debits on revenue and expense lines | A future statement engine reversing a refund or subtracting a discount twice | A wrong section that leaves net income unchanged |
| Sum debits less credits on all remaining lines | An omitted counterpart or a sign error on one side | Both sides use the same selected entries. Balanced entries guarantee agreement when partitioned consistently. |
| Add the monthly losses of $21,529.65, $13,230.25 and $9,720.24 | Gaps or overlaps when splitting the quarter | A systematic exclusion in every period |
| Check individual months, accounts, entry counts and selected days against hand calculations | Wrong dates, statuses or compensating errors hidden by a correct quarter | Missing real-world transactions absent from the supplied source |

**Interview example.** If we spread the $9,000 rent evenly, Q1 would still match. January would show $6,000 too little expense. January 1 alone must produce a $9,000 loss. This is why the tests assert specific days as well as the quarter.

**Scope of the evidence.** These checks establish consistency with the supplied ledger and the documented assumptions. They cannot certify completeness or business accuracy. Once the report exists, compare its account rows, section subtotals, API and displayed values with these benchmarks. Keep the audit independent of that implementation.
