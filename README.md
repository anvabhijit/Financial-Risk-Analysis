# Financial Risk Analysis with Python

**Transaction analytics · Account profiling · Statistical anomaly detection · Hypothesis testing**

A six-part data analysis project completed as part of the Internshala Data Science training program. It demonstrates an end-to-end approach to cleaning financial transaction records, exploring credit and debit flows, profiling accounts, identifying statistical review indicators, visualizing findings and conducting hypothesis tests.

> **Data disclosure:** The original training dataset was not included in the submission archive and is not redistributed here. The public repository uses a fully synthetic, reproducible demonstration dataset with the original schema. All notebook outputs, charts and metrics presented below are illustrations, not actual Morgan Stanley data or findings. This is coursework, not work performed for or endorsed by a financial institution.

![Synthetic demonstration of financial transaction analytics](assets/demo_analysis_summary.png)

## Analysis workflow

| Task | Notebook | Approach |
| --- | --- | --- |
| 1 | [Data cleaning](notebooks/01_data_cleaning.ipynb) | Parse currency-like fields and explicit date formats, normalize categories, audit invalid values and exact duplicate rows |
| 2 | [Transactional analysis](notebooks/02_transactional_analysis.ipynb) | Monthly and yearly credit/debit summaries, net inflow ranks, 60-day transaction-gap indicators |
| 3 | [Account profiling](notebooks/03_account_profiling.ipynb) | Activity-level segmentation, average balance, transaction magnitude, high-inflow and low-balance profiles |
| 4 | [Risk indicators](notebooks/04_risk_indicators.ipynb) | Withdrawal frequency, balance volatility, negative-balance observations and IQR outliers |
| 5 | [Exploratory visualizations](notebooks/05_exploratory_visualizations.ipynb) | Distributions, regional volumes, balances by account type and risk-score scatter plots |
| 6 | [Hypothesis testing](notebooks/06_hypothesis_testing.ipynb) | Unequal-variance Welch t-test using one average balance per account |

Shared data cleaning and analytical functions are implemented in [src/financial_risk.py](src/financial_risk.py), rather than repeating preprocessing in every notebook.

## Data and methodology

The [demo dataset](data/demo_transactions.csv) contains 800 generated transaction rows across 100 fictional accounts in 2023. IDs beginning with DEMO-, organization labels and numerical values are artificial. The seeded [generator](scripts/generate_demo_data.py) reproduces the data, including an intentional duplicate, invalid date and invalid amount to exercise the cleaning workflow.

See the [data dictionary](data/README.md) for the 15 source columns and instructions for privately using authorized training data.

**Analytical rules**

- Deposits are credits; withdrawals, payments and transfers are treated as debits by amount magnitude. Transfer direction is not independently known.
- Account activity: low = fewer than 10 records, medium = 10–20, high = more than 20.
- A gap of 60 days or longer between recorded transactions indicates possible inactivity, not proof of current account dormancy.
- Large withdrawals exceed the 75th percentile of observed withdrawal amounts; at least two large withdrawals trigger the frequency flag.
- Balance volatility is the sample standard deviation when at least two valid observations exist. Values above the 75th percentile are marked for exploratory review.
- Transaction magnitude outliers are identified outside the 1.5 × IQR bounds. A negative recorded balance is a separate observation, not automatically a confirmed overdraft.
- Review flags are heuristic and do not constitute a prediction of fraud, default, or creditworthiness.

## Demonstration results

These results refer **only to generated demo data**.

| Metric | Result |
| --- | ---: |
| Raw synthetic transaction rows | 800 |
| Cleaned rows | 799 |
| Exact duplicate rows removed | 1 |
| Invalid dates retained and flagged | 1 |
| Invalid amounts retained and flagged | 1 |
| Fictional accounts | 100 |
| Accounts with a recorded 60-day transaction gap | 85 |
| Accounts with at least one exploratory review flag | 57 |
| Transaction magnitude IQR outliers | 57 |

For the hypothesis test, accounts are split by their median total transaction magnitude and compared using one average balance per account. The demo one-sided Welch statistic is approximately -0.0197 (p = 0.5078). At alpha = 0.05, the test fails to reject the null hypothesis; it does not demonstrate that high-volume accounts have higher average balances. This is not a conclusion about real customers.

## Technical revisions for the portfolio

The six original task themes and analysis objectives are retained. The revision addresses methodological and portability issues identified in the submission:

- Removed absolute Windows paths and introduced a shared preprocessing module with a dataset schema check.
- Added explicit day-month-year and ISO date parsing. The historical Task 1 output had only 312 non-null dates out of 800; the original CSV is unavailable, so the corrected number of valid historical dates cannot be established here.
- Implemented yearly totals in addition to monthly totals.
- Refined large-withdrawal flags to use actual withdrawals, not all debit types or zero-filled deposit values.
- Used the account as the unit of analysis for hypothesis testing, rather than repeated transaction-level observations for the same account.

The [original submission report](reports/original_submission_report.docx) is preserved for historical context, with the submission video link removed and a note distinguishing the historical results from the current synthetic demonstration.

## Run locally

Python 3.12 recommended. From the repository root in Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
jupyter lab
```

Open the notebooks in numerical order and run all cells. They independently load the included demo data by default.

Regenerate the synthetic snapshot:

```powershell
python scripts/generate_demo_data.py
```

Run the included automated checks:

```powershell
python -m unittest discover -s tests -v
```

To use the original training CSV **only if you are authorized to access it**, place it inside the ignored `data/private/` directory, then launch Jupyter from a PowerShell session with:

```powershell
$env:FINANCIAL_RISK_DATA_PATH = (Resolve-Path "data/private/morgan_stanely.csv").Path
jupyter lab
```

All notebooks will use that path rather than the demo file. Clear notebook outputs containing private records before sharing or committing. Remove the environment variable to return to the demo:

```powershell
Remove-Item Env:FINANCIAL_RISK_DATA_PATH
```

## Repository structure

```text
.
├── README.md
├── requirements.txt
├── .gitignore
├── assets/
│   └── demo_analysis_summary.png
├── data/
│   ├── README.md
│   └── demo_transactions.csv
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   ├── 02_transactional_analysis.ipynb
│   ├── 03_account_profiling.ipynb
│   ├── 04_risk_indicators.ipynb
│   ├── 05_exploratory_visualizations.ipynb
│   └── 06_hypothesis_testing.ipynb
├── reports/
│   └── original_submission_report.docx
├── scripts/
│   └── generate_demo_data.py
├── src/
│   └── financial_risk.py
└── tests/
    └── test_financial_risk.py
```

## Validation and limitations

- All 32 notebook code cells were executed successfully against the demo dataset using a sequential Python cell runner; all six files pass notebook format validation.
- The three unit tests cover date parsing, numeric parsing, duplicate handling, data quality counts, flow reconciliation, account profiling and flag consistency.
- The original CSV was not available for testing. The historical figures have not been reproduced, and the revised code has not been validated against that original file.
- A live Jupyter kernel was not run in the validation environment.
- Statistical interpretation assumes independent account observations; customers with multiple related accounts or other clustering may violate that assumption. No causal claims or operational risk decisions should be based on this exercise.

## Author

**Annavarapu Naga Venkata Abhijit** — Computer Science (Data Science)

Originally completed as an Internshala Data Science training project. The portfolio revision maintains the original task structure while improving reproducibility, data handling and statistical validity.
