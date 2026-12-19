# Data dictionary

The included `demo_transactions.csv` was generated specifically for a public, reproducible project demonstration. It does not contain real customer or transaction records, is not the original Internshala training dataset, and does not represent any real company. Generate it again with `python scripts/generate_demo_data.py` from the repository root.

| Original column name | Description |
| --- | --- |
| TransactionID | Transaction identifier |
| CustomerID | Customer identifier |
| AccountID | Account identifier |
| AccountType | Savings, current, credit or loan account type |
| TransactionType | Deposit, withdrawal, payment or transfer |
| Product | Product category |
| Firm | Firm label |
| Region | Region label |
| Manager | Manager label |
| TransactionDate | Recorded transaction date; day-month-year or ISO |
| TransactionAmount | Transaction amount in dataset units; currency-like formatting supported |
| AccountBalance | Recorded account balance, not necessarily a complete account ledger |
| RiskScore | Recorded numerical score; no validated score definition is supplied |
| CreditRating | Recorded numerical credit rating; not used for an operational decision |
| TenureMonths | Recorded tenure in months |

The public demo uses arbitrary monetary units and values. One exact duplicate and one invalid date and amount are deliberately included to exercise the audit. The generator uses a fixed seed of 42.

The original data must be obtained separately through an authorized source. Place private data in `data/private/` (ignored by Git) and use the `FINANCIAL_RISK_DATA_PATH` environment variable as described in the root README. Never commit private data or notebook outputs that reveal it.
