# Decisions log – PD model

## 2026-12-18 – Data source
- **Decision:** Use Lending Club accepted loans 2007–2018Q4 (Kaggle dataset wordsforthewise/lending-club, file accepted_2007_to_2018Q4.csv.gz).
- **Reason:** Large public consumer-loan dataset with many application and credit-bureau variables, suitable for scorecard development.
- **Impact:** [rows] loans, 151 columns.
- **Reference:** Siddiqi, Intelligent Credit Scoring, ch. 6 (data availability and quality review).

## 2026-12-18 – Rejected applications not used
- **Decision:** Do not use the rejected applications file.
- **Reason:** Rejected applicants have no repayment outcome (no target) and only 9 variables.
- **Impact:** Model is built on accepted loans only. Known limitation: selection bias (no reject inference).
- **Reference:** Siddiqi, ch. 10, "Reject Inference" (pp. 215–236).

## 2026-12-18 – Removal of summary rows
- **Decision:** Remove rows with missing loan_amnt.
- **Reason:** They are summary/footer rows in the file, not loans.
- **Impact:** [number] rows removed.

## 2026-12-18 – Variable classification
- **Decision:** Classify the 151 columns by group, availability at application and model use (reports/LCDataDictionary_classified.xlsx).
- **Reason:** Identify leakage (information recorded after origination) and columns with no risk information before modelling.
- **Impact:** 111 known at application, 40 not known (leakage). Model use: 77 candidate, 19 review, 4 benchmark, 2 sampling, 2 target, 47 excluded.

## 2026-12-18 – Removal of excluded columns
- **Decision:** Drop the 47 columns marked as excluded.
- **Reason:** Leakage (payment, hardship and settlement


Target definition (12-month default). Bad statuses (Charged Off, Default, Late 31–120) with estimated default date (last_pymnt_d + 4 months) within 12 months of issue_d, or no payment ever, are 1; all others 0. Loans issued in 2018 excluded (less than 12 months of observation). Result: 58,511 defaults out of 1,671,166 loans (3.5 %). Bad rate by year between 2.7 % (2013) and 4.0 % (2016), increasing from 2015. Limitations: default date approximated; cures within the window not observable.