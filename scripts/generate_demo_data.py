"""Generate the fully synthetic, reproducible demo CSV. Not original coursework data."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(42)
account_count = 100
row_count = 799
account_weights = rng.lognormal(0, 0.8, account_count)
account_weights /= account_weights.sum()
account_choices = np.r_[np.arange(account_count), rng.choice(account_count, row_count-account_count, p=account_weights)]
rng.shuffle(account_choices)
base_balance = rng.uniform(500, 160000, account_count)
account_types = rng.choice(["Savings", "Current", "Credit", "Loan"], account_count)
products = {"Savings": "Savings Account", "Current": "Current Account", "Credit": "Credit Card", "Loan": "Personal Loan"}
regions = rng.choice(["East", "West", "North", "South", "Central"], account_count)
account_scale = rng.uniform(.65, 1.45, account_count)
rows = []
for i, acc in enumerate(account_choices):
    kind = rng.choice(["Deposit", "Withdrawal", "Payment", "Transfer"], p=[.31,.29,.23,.17])
    amount = float(np.round(rng.lognormal(9.4, 0.8) * account_scale[acc], 2))
    balance = float(np.round(base_balance[acc] + rng.normal(0, 13000), 2))
    date = pd.Timestamp("2023-01-01") + pd.Timedelta(days=int(rng.integers(0,365)))
    amount_text = f"{amount:.2f}" if i % 3 else f"${amount:,.2f}"
    if i == 17: amount_text = "invalid"
    balance_text = f"({abs(balance):,.2f})" if balance < 0 else f"{balance:,.2f}"
    date_text = date.strftime("%Y-%m-%d") if i % 12 == 0 else date.strftime("%d-%m-%Y")
    if i == 36: date_text = "invalid"
    a_type = account_types[acc]
    rows.append({"TransactionID": f"DEMO-TXN-{i+1:04d}", "CustomerID": f"DEMO-CUST-{acc+1:03d}",
                 "AccountID": f"DEMO-ACC-{acc+1:03d}", "AccountType": a_type, "TransactionType": kind.lower() if i%11==0 else kind,
                 "Product": products[a_type], "Firm": f"Demo Firm {acc%5+1}", "Region": regions[acc], "Manager": f"Demo Manager {acc%8+1}",
                 "TransactionDate":date_text, "TransactionAmount":amount_text, "AccountBalance":balance_text,
                 "RiskScore":f"{rng.uniform(1,100):.2f}", "CreditRating":int(rng.integers(300,851)), "TenureMonths":int(rng.integers(1,121))})
rows.append(rows[2].copy())  # intentional exact duplicate for demonstrating cleaning
path=ROOT/"data"/"demo_transactions.csv"
pd.DataFrame(rows).to_csv(path,index=False)
print(f"Wrote {len(rows)} fully synthetic records to {path.relative_to(ROOT)}")
