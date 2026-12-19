"""Shared cleaning and descriptive analytics for the financial risk coursework."""
from pathlib import Path
import os
import numpy as np
import pandas as pd

REQUIRED_COLUMNS = [
    "TransactionID", "CustomerID", "AccountID", "AccountType", "TransactionType",
    "Product", "Firm", "Region", "Manager", "TransactionDate",
    "TransactionAmount", "AccountBalance", "RiskScore", "CreditRating", "TenureMonths",
]
FINANCIAL_COLUMNS = ["TransactionAmount", "AccountBalance", "RiskScore", "CreditRating"]
DEBIT_TYPES = ["Withdrawal", "Payment", "Transfer"]


def parse_number(values):
    """Parse currency-like numbers without converting invalid strings into false values."""
    cleaned = values.astype("string").str.strip()
    cleaned = cleaned.str.replace(r"^\((.+)\)$", r"-\1", regex=True)
    cleaned = cleaned.str.replace("−", "-", regex=False)
    cleaned = cleaned.str.replace(r"(?i)\b(?:INR|USD|GBP|EUR)\b", "", regex=True)
    cleaned = cleaned.str.replace(r"[,₹$£€\s]", "", regex=True)
    return pd.to_numeric(cleaned, errors="coerce")


def parse_dates(values):
    """Use explicit day-month-year parsing, plus ISO and day/month/year formats."""
    raw = values.astype("string").str.strip()
    result = pd.to_datetime(raw, format="%d-%m-%Y", errors="coerce")
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        result = result.fillna(pd.to_datetime(raw, format=fmt, errors="coerce"))
    return result


def load_data(project_root):
    override = os.environ.get("FINANCIAL_RISK_DATA_PATH")
    path = Path(override).expanduser().resolve() if override else Path(project_root) / "data" / "demo_transactions.csv"
    if not path.is_file():
        raise FileNotFoundError(f"Dataset not found: {path}")
    raw = pd.read_csv(path, dtype={"TransactionID": "string", "CustomerID": "string", "AccountID": "string"})
    missing = sorted(set(REQUIRED_COLUMNS) - set(raw.columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    source = "USER-SUPPLIED DATA (private)" if override else "SYNTHETIC DEMO DATA (not original training data)"
    return raw, source


def clean_data(raw):
    """Remove exact duplicates; retain and report invalid dates/numbers rather than impute."""
    df = raw.copy()
    count_before = len(df)
    df = df.drop_duplicates().copy()
    audit = {"input_rows": count_before, "exact_duplicates_removed": count_before - len(df)}
    for col in FINANCIAL_COLUMNS:
        cleaned = parse_number(df[col])
        audit[f"invalid_or_missing_{col}"] = int(cleaned.isna().sum())
        df[col] = cleaned
    df["TransactionDate"] = parse_dates(df["TransactionDate"])
    audit["invalid_or_missing_TransactionDate"] = int(df["TransactionDate"].isna().sum())
    for col in ["AccountType", "TransactionType", "Region", "Product", "Firm", "Manager"]:
        df[col] = df[col].astype("string").str.strip().str.title()
    for col in ["TransactionID", "AccountID", "CustomerID"]:
        df[col] = df[col].astype("string").str.strip().replace("", pd.NA)
    audit["missing_account_id"] = int(df["AccountID"].isna().sum())
    audit["duplicate_transaction_ids"] = int(df["TransactionID"].dropna().duplicated().sum())
    df["TenureMonths"] = pd.to_numeric(df["TenureMonths"], errors="coerce")
    audit["invalid_or_missing_TenureMonths"] = int(df["TenureMonths"].isna().sum())
    audit["clean_rows"] = len(df)
    return df.reset_index(drop=True), pd.Series(audit, name="Count")


def add_flows(df):
    """Classify deposit credits and withdrawal/payment/transfer debits by amount magnitude."""
    df = df.copy()
    amount = df["TransactionAmount"].abs()
    known = df["TransactionType"].isin(["Deposit", *DEBIT_TYPES]) & amount.notna()
    df["CreditAmount"] = amount.where(df["TransactionType"].eq("Deposit"), 0.0).where(known)
    df["DebitAmount"] = amount.where(df["TransactionType"].isin(DEBIT_TYPES), 0.0).where(known)
    return df


def flow_summary(df, period):
    valid = df.dropna(subset=["TransactionDate", "CreditAmount", "DebitAmount"]).copy()
    valid["Period"] = valid["TransactionDate"].dt.to_period(period)
    totals = valid.groupby("Period")[["CreditAmount", "DebitAmount"]].sum().sort_index()
    totals["NetTransaction"] = totals["CreditAmount"] - totals["DebitAmount"]
    return totals


def account_flows(df):
    grouped = df.dropna(subset=["AccountID", "CreditAmount", "DebitAmount"]).groupby("AccountID")
    totals = grouped[["CreditAmount", "DebitAmount"]].sum()
    totals["NetInflow"] = totals["CreditAmount"] - totals["DebitAmount"]
    return totals


def inactivity_gaps(df, days=60):
    df = df.dropna(subset=["AccountID", "TransactionDate"]).sort_values(["AccountID", "TransactionDate"]).copy()
    df["DateGap"] = df.groupby("AccountID")["TransactionDate"].diff().dt.days
    return df.loc[df["DateGap"].ge(days), ["AccountID", "TransactionDate", "DateGap"]]


def activity_level(n):
    if n > 20:
        return "High"
    if n >= 10:
        return "Medium"
    return "Low"


def account_profiles(df):
    valid = df.dropna(subset=["AccountID"]).copy()
    valid["TransactionMagnitude"] = valid["TransactionAmount"].abs()
    profiles = valid.groupby("AccountID").agg(
        TxnCount=("TransactionID", "size"),
        AvgBalance=("AccountBalance", "mean"),
        TotalTxnVolume=("TransactionMagnitude", lambda v: v.sum(min_count=1)),
    )
    profiles["ActivityLevel"] = profiles["TxnCount"].map(activity_level)
    return profiles.join(account_flows(df)[["NetInflow"]])


def risk_review(df, withdrawal_count_threshold=2):
    """Heuristic review flags, not evidence of fraud or a validated risk model."""
    df = df.dropna(subset=["AccountID"]).copy()
    amount = df["TransactionAmount"].abs()
    withdrawals = df.loc[df["TransactionType"].eq("Withdrawal") & amount.notna()].copy()
    withdrawals["Magnitude"] = withdrawals["TransactionAmount"].abs()
    threshold = withdrawals["Magnitude"].quantile(0.75)
    large = withdrawals[withdrawals["Magnitude"].gt(threshold)]
    large_counts = large.groupby("AccountID").size().rename("LargeWithdrawalCount")
    balances = df.groupby("AccountID")["AccountBalance"]
    volatility = balances.std().rename("BalanceVolatility")
    balance_counts = balances.count().rename("BalanceObservations")
    volatile_threshold = volatility.quantile(0.75)
    q1, q3 = amount.quantile([0.25, 0.75])
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    anomalous = df[amount.lt(lo) | amount.gt(hi)].copy()
    negative = df[df["AccountBalance"].lt(0)]
    flags = pd.concat([large_counts, volatility, balance_counts,
                       negative.groupby("AccountID").size().rename("NegativeBalanceCount"),
                       anomalous.groupby("AccountID").size().rename("IQRAnomalyCount")], axis=1)
    for col in ["LargeWithdrawalCount", "NegativeBalanceCount", "IQRAnomalyCount"]:
        flags[col] = flags[col].fillna(0).astype(int)
    flags["FrequentLargeWithdrawals"] = flags["LargeWithdrawalCount"].ge(withdrawal_count_threshold)
    flags["HighVolatility"] = flags["BalanceVolatility"].gt(volatile_threshold)
    flags["ObservedNegativeBalance"] = flags["NegativeBalanceCount"].gt(0)
    flags["TransactionOutlier"] = flags["IQRAnomalyCount"].gt(0)
    flag_cols = ["FrequentLargeWithdrawals", "HighVolatility", "ObservedNegativeBalance", "TransactionOutlier"]
    flags["ReviewFlag"] = flags[flag_cols].any(axis=1)
    thresholds = {"large_withdrawal_q75": float(threshold), "volatility_q75": float(volatile_threshold),
                  "iqr_lower": float(lo), "iqr_upper": float(hi)}
    return flags, thresholds, anomalous
