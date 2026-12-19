import unittest
from pathlib import Path
import sys
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from financial_risk import parse_number, parse_dates, clean_data, load_data, add_flows, account_profiles, flow_summary, inactivity_gaps, risk_review

class TestFinancialRisk(unittest.TestCase):
    def test_dates(self):
        parsed=parse_dates(pd.Series(["06-01-2023", "17-02-2023", "2023-03-25", "invalid"]))
        self.assertEqual(str(parsed.iloc[0].date()),"2023-01-06")
        self.assertEqual(str(parsed.iloc[1].date()),"2023-02-17")
        self.assertEqual(str(parsed.iloc[2].date()),"2023-03-25")
        self.assertTrue(pd.isna(parsed.iloc[3]))
    def test_currency(self):
        result=parse_number(pd.Series(["1,000.50","$3,000.25","(2,000.00)","invalid",None]))
        self.assertEqual(result.iloc[0],1000.50)
        self.assertEqual(result.iloc[1],3000.25)
        self.assertEqual(result.iloc[2],-2000)
        self.assertTrue(pd.isna(result.iloc[3]))
        self.assertTrue(pd.isna(result.iloc[4]))
    def test_transactions(self):
        raw,_=load_data(ROOT)
        clean,audit=clean_data(raw)
        self.assertEqual(audit["exact_duplicates_removed"],1)
        self.assertEqual(audit["invalid_or_missing_TransactionDate"],1)
        self.assertEqual(audit["invalid_or_missing_TransactionAmount"],1)
        self.assertEqual(len(clean),799)
        flows=add_flows(clean)
        monthly=flow_summary(flows,"M")
        yearly=flow_summary(flows,"Y")
        self.assertTrue(np.isclose(monthly.NetTransaction.sum(),yearly.NetTransaction.sum()))
        profiles=account_profiles(flows)
        self.assertEqual(len(profiles),100)
        self.assertTrue(inactivity_gaps(flows).DateGap.ge(60).all())
        flags, thresholds, anomalies=risk_review(flows)
        self.assertEqual(len(flags),100)
        self.assertTrue(flags.ReviewFlag.isin([True,False]).all())
        self.assertTrue(flags.loc[flags.FrequentLargeWithdrawals,"LargeWithdrawalCount"].ge(2).all())

if __name__=="__main__":
    unittest.main()
