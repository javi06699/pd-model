# Decisions log — 12-month PD model (Lending Club, IRB-style)

This log records every modelling decision: what was decided, why, and the evidence. Entries are grouped by project phase, in the order they were made.

Reference: Siddiqi, *Intelligent Credit Scoring* (2nd ed.); EBA GL/2017/16; ECB guide to internal models.

---

## Phase 0 — Project set-up

| # | Decision | Rationale |
|---|---|---|
| 0.1 | Dataset: Lending Club accepted loans 2007–2018Q4 (Kaggle `wordsforthewise/lending-club`), ~2.26M loans, 151 columns | Large, public, retail unsecured lending with application data and payment outcomes. Freddie Mac kept as a possible future extension (mortgages). |
| 0.2 | Model type: application scorecard with logistic regression on WoE variables | Industry standard for regulatory retail PD (Siddiqi). Interpretable, monotonic and easy to validate. |
| 0.3 | Environment: conda env `pd-model` (Python 3.11), VS Code + Jupyter, Git/GitHub. Data files excluded from git via `.gitignore`. | Reproducibility; raw data is too large and not ours to redistribute. |
| 0.4 | **Rejected applications file not used** (2026-12-18) | Rejected applicants have no repayment outcome (no target) and only 9 variables. Known limitation: selection bias, no reject inference (Siddiqi, ch. 10, "Reject Inference", pp. 215–236). |
| 0.5 | **Summary/footer rows removed**: rows with missing `loan_amnt` (2026-12-18) | They are summary rows in the file, not loans. Rows removed: [number — fill in from notebook 01]. |
| 0.6 | **Variable classification** in `reports/LCDataDictionary_classified.xlsx` (group, known at application, model use) (2026-12-18) | Identify leakage and columns with no risk information before modelling. 111 known at application, 40 not known (leakage). Model use: 77 candidate, 19 review, 4 benchmark, 2 sampling, 2 target, 47 excluded (Siddiqi, ch. 6, data availability and quality review). |
| 0.7 | **The 47 columns marked as excluded dropped** (2026-12-18) | Leakage (payment, hardship and settlement information recorded after origination) or no risk information (IDs, free text, URLs). |

## Phase 1 — Population

| # | Decision | Rationale / evidence |
|---|---|---|
| 1.1 | Keep loans issued from **2012** onwards (removed 42,535 loans from 2007–2011) | Early years are small, with different credit policy and product mix. |
| 1.2 | Exclude **2018** | Loans too recent to observe a full 12-month outcome window. |
| 1.3 | Credit-policy exclusion applied (removed 0 loans in the 2012+ population) | Loans outside LC's credit policy are not representative of the scored population. |
| 1.4 | Exclude **joint applications**, and drop all joint/`sec_app` columns and `application_type` | Different risk profile and information set; the model targets individual borrowers. |
| 1.5 | Drop **14 late-collected bureau variables** (100% missing 2012–2014, ~95% in 2015): `open_rv_24m`, `inq_fi`, `max_bal_bc`, `open_il_24m`, `open_rv_12m`, `total_bal_il`, `open_act_il`, `open_il_12m`, `total_cu_tl`, `inq_last_12m`, `open_acc_6m`, `all_util`, `mths_since_rcnt_il`, `il_util` | Not available for the development period; would make the model unusable on older data and break the OOT comparison. |
| 1.6 | Drop variables **not known at application** (payment, recovery, hardship, settlement fields) | Avoid target leakage: the model may only use information available when the decision is made. |
| 1.7 | Exclude `addr_state`, `initial_list_status`, `disbursement_method` | Fair-lending concern (geography), and operational fields with no credit meaning. |

Resulting population: 2,097,423 loans × 73 columns before the target definition.

## Phase 2 — Target definition

| # | Decision | Rationale / evidence |
|---|---|---|
| 2.1 | **Single target: default within 12 months of issue** (target B). A two-target design (A/B) was considered and rejected. | Matches the Basel 12-month PD horizon. One clear definition is easier to document and validate. |
| 2.2 | Bad statuses: `Charged Off`, `Default`, `Late (31-120 days)`. A loan is bad (1) if it has a bad status **and** `last_pymnt_d + 4 months ≤ issue_d + 12 months`, or if it never made a payment. Everything else is good (0). | The 4-month lag approximates the point at which the loan reached 90+ days past due (the Basel default definition), so only defaults that happened inside the 12-month window count. |
| 2.3 | Loans with insufficient outcome window removed | Every loan in the sample needs 12 months of observation. |

**Results:** 58,511 defaults out of 1,671,166 loans (**3.5%** bad rate). All 58,511 come from `Charged Off`; current `Late`/`Default` loans fell outside the 12-month window.

Bad rate by issue year: 2012 3.16%, 2013 2.65%, 2014 2.88%, 2015 3.39%, 2016 4.01%, 2017 3.77%. Long-run average ≈ **3.3%** (reference for regulatory calibration). The bad rate rises from 2015 onwards.

**Limitations:** the default date is approximated (`last_pymnt_d` + 4 months), and cures within the window are not observable.

## Phase 2b — Sample split

| # | Decision | Rationale |
|---|---|---|
| 2.4 | **Out-of-time (OOT)** sample: loans issued 2016–2017 | Tests whether the model holds up on a later, riskier period. |
| 2.5 | Development sample 2012–2015, split **70% train / 30% test**, stratified by year × target, `random_state=42` | Same bad rate and year mix in both samples; reproducible. |
| 2.6 | Samples saved as parquet (`df_train`, `df_test`, `df_oot`) | Fast reloading; every later step uses the same split. |

## Phase 3 — Variable preparation

| # | Decision | Rationale |
|---|---|---|
| 3.1 | `term` converted to numeric months; `emp_length` to years (`<1` → 0, `10+` → 10, missing kept as missing) | Numeric variables bin more naturally; missing is handled as its own group by the binning. |
| 3.2 | `credit_history_months` derived from `earliest_cr_line`; **77 values above 720 months capped at 720** | Implausible values (data errors); capping avoids distorted bins. |
| 3.3 | Derived variables (`src/features.py`): `fico_mean`, `loan_to_income`, `revol_bal_to_income`, `debt_ex_mort_to_income`, `total_debt_to_income`, `bc_limit_to_income`, `open_acc_ratio`, `recent_acc_ratio`, `has_any_derog`. `fico_range_low/high` dropped after creating `fico_mean`. Income of 0 treated as missing. | Ratios capture affordability and credit behaviour better than raw amounts, and stay interpretable. All calculations are row-by-row, so they are safe to apply to any sample. |
| 3.4 | Variable lists defined in `src/config.py`: 6 ID/benchmark columns, 3 excluded, 3 categorical, 67 numerical (76 columns in total) | One source of truth for every notebook. `grade`, `sub_grade`, `int_rate`, `installment` kept only as benchmarks (they are LC's own risk output, so using them would be leakage). |

## Phase 4 — Binning (fine and coarse classing)

| # | Decision | Rationale / evidence |
|---|---|---|
| 4.1 | Optimal binning with `optbinning` `BinningProcess`, **fitted on train only**: `min_bin_size=0.05`, `max_n_bins=8`, `monotonic_trend="auto_asc_desc"` for numerical variables | Each bin holds at least 5% of the population (stable WoE). Monotonic trends make every variable explainable. Limiting `fico_mean` from 13 to 8 bins cost only 0.0005 IV (0.0926 → 0.0921). |
| 4.2 | Missing and special values transformed with `metric_missing="empirical"` and `metric_special="empirical"` | The default (0) silently merged missing values into another bin (e.g. 68,164 missing `mths_since_recent_inq` assigned to the riskiest bin). Empirical WoE gives missing its own observed risk. |
| 4.3 | **IV filter: keep variables with IV ≥ 0.02** → 28 variables | Siddiqi thresholds: < 0.02 not predictive. Top variables: `recent_acc_ratio` 0.145, `acc_open_past_24mths` 0.112, `num_tl_op_past_12m` 0.104, `fico_mean` 0.092. No variable above 0.5 (no sign of leakage). |
| 4.4 | Weak delinquency variables (`delinq_2yrs`, `pub_rec`, etc.) dropped by the IV filter | Low IV is explained by selection: LC already rejects most applicants with recent delinquencies. |
| 4.5 | **Business review of trends:** all 25 numerical trends match business logic | `tot_cur_bal` / `avg_cur_bal` show falling risk with higher balances — explained by mortgage balances (homeowners are safer). |
| 4.6 | Categorical variables kept: `purpose` (IV 0.048; credit_card and car safest, rare purposes riskiest), `home_ownership` (0.040; MORTGAGE safest, RENT riskiest), `verification_status` (0.048; Verified riskiest, flagged as a selection effect) | `verification_status` kept for now but flagged as doubtful: LC verifies income more often for riskier applicants. |
| 4.7 | **Stability check** (bad rate by bin on train/test/OOT): all 28 stable. Spearman rank correlation of bin bad rates: train–test ≥ 0.90, train–OOT ≥ 0.93 (minimum `avg_cur_bal`) | Bins keep their risk order over time. OOT bad rates are higher in every bin: a level shift to be handled by calibration, not a ranking problem. |
| 4.8 | One OOT/test loan with an unseen `purpose` category (`educational`) falls into bin −1 | Negligible (1 loan); noted, no action. |
| 4.9 | Binning saved as `models/binning_process.pkl` | Same transformation reused for test, OOT and production scoring. |

Outputs: `reports/iv_summary.csv`, `reports/trend_table.csv`, `reports/stability_summary.csv`.

## Phase 5 — Variable selection and model

| # | Decision | Rationale / evidence |
|---|---|---|
| 5.1 | **Correlation filter** (WoE, \|r\| > 0.7): 10 pairs; in each pair the variable with lower IV removed. Dropped 8: `tot_cur_bal`, `credit_history_months`, `avg_cur_bal`, `total_rev_hi_lim`, `total_bc_limit`, `acc_open_past_24mths`, `mo_sin_rcnt_rev_tl_op`, `mo_sin_rcnt_tl` → 20 variables | Highly correlated variables add little information and make coefficients unstable. |
| 5.2 | **VIF check** on the 20 variables: all ≤ 2.5 (max `bc_open_to_buy` 2.50) → none dropped | No multicollinearity problem. |
| 5.3 | Full logit with 20 variables + constant: Pseudo R² 0.053. **`mort_acc` had a positive coefficient (+0.156)** → dropped → 19 variables, all coefficients negative and p < 0.05 | With this WoE convention (ln(%good/%bad)), every coefficient must be negative. A positive sign means the variable contradicts its own binning (overlap with other variables). |
| 5.4 | A model without a constant was fitted by mistake (Pseudo R² −3.56) and corrected with `sm.add_constant` | Recorded for transparency. |
| 5.5 | **Forward stepwise selection by Gini gain** (`src/selection.py`), run first with `min_gain=0` to see the full curve; **cut-off: stop when the best candidate adds < 0.005 Gini** | Siddiqi favours parsimony. The curve flattens after 9 variables: the 10th (`num_tl_op_past_12m`) adds < 0.5 Gini points. |
| 5.6 | **Final model: 9 variables** — `recent_acc_ratio`, `dti`, `fico_mean`, `inq_last_6mths`, `loan_to_income`, `purpose`, `home_ownership`, `term`, `bc_util` | Gini 0.372 vs 0.389 with all 19 (96% of the discrimination with half the variables). Easier to explain, monitor and keep stable. A likelihood-ratio test would favour 19 variables, but with 600k rows even tiny gains are significant; the practical gain is small. |
| 5.7 | `verification_status` not selected by forward selection | Resolves the doubt from 4.6: it adds little once the other variables are in. |
| 5.8 | Final model checks: all coefficients negative (−0.65 to −0.98), all p-values ≈ 0 (min \|z\| 16.4), constant −3.43 (≈ 3.1% PD), **VIF ≤ 1.21** | Balanced contributions; no variable dominates or is redundant. Coefficients near −1 are expected with WoE inputs. |

**Final coefficients** (`reports/final_model_coefficients.csv`):

| Variable | Coefficient |
|---|---|
| const | −3.4317 |
| purpose | −0.9826 |
| inq_last_6mths | −0.8470 |
| bc_util | −0.8466 |
| recent_acc_ratio | −0.8447 |
| loan_to_income | −0.8289 |
| term | −0.7872 |
| home_ownership | −0.7604 |
| dti | −0.7437 |
| fico_mean | −0.6470 |

**Performance** (`reports/final_model_performance.csv`), model fitted on train only:

| Sample | AUC | Gini | KS |
|---|---|---|---|
| Train | 0.6861 | 0.3723 | 0.2678 |
| Test | 0.6767 | 0.3534 | 0.2604 |
| OOT | 0.6713 | 0.3426 | 0.2463 |

- Train → test: −1.9 Gini points (no material overfitting).
- Train → OOT: −3.0 Gini points (discrimination holds two years later, despite a riskier population).
- A confusion matrix is not used for validation: a PD model outputs probabilities and makes no accept/reject decision. Threshold-free metrics (AUC, Gini, KS) and calibration are the standard.

Saved: `models/pd_logit.pkl`, `models/final_vars.json`.

### Calibration check by PD decile (2026-12-21)

Predicted PD vs observed default rate, by decile of predicted PD (`src/evaluation.py`, `calibration_table`). Ratio = observed / predicted (> 1 means the model underestimates).

**Overall** (`reports/calibration_overall.csv`):

| Sample | Observed default rate | Mean predicted PD | Ratio |
|---|---|---|---|
| Train | 3.14% | 3.14% | 1.000 |
| Test | 3.14% | 3.13% | 1.002 |
| OOT | 3.90% | 3.00% | **1.299** |

**Ratio by decile** (`reports/calibration_train.csv`, `_test.csv`, `_oot.csv`):

| Decile | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Train | 0.78 | 0.90 | 0.96 | 0.98 | 1.04 | 1.09 | 1.02 | 1.05 | 1.03 | 0.95 |
| Test | 0.94 | 1.02 | 0.97 | 1.04 | 1.05 | 1.04 | 1.05 | 1.03 | 1.04 | 0.92 |
| OOT | 1.20 | 1.32 | 1.33 | 1.33 | 1.38 | 1.39 | 1.32 | 1.31 | 1.30 | 1.22 |

| # | Finding / decision | Rationale |
|---|---|---|
| 5.9 | **Train and test well calibrated.** Train ratio is exactly 1 overall by construction (maximum likelihood with a constant forces mean predicted PD = observed rate on the fitting sample), so test and OOT are the real evidence. Test: ratio 1.00 overall, 0.92–1.05 by decile. | Deviations are small and show no systematic slope. Both extremes (deciles 0 and 9) are slightly conservative (overestimated), which is the safe side for capital. |
| 5.10 | **OOT underestimated by ~30%** (observed 3.90% vs predicted 3.00%), with a roughly **constant ratio of 1.20–1.39 across all deciles**. Observed default rates still rise monotonically from 0.97% (decile 0) to 9.10% (decile 9). | This is a **level shift**, not a ranking problem: the 2016–2017 population was riskier than 2012–2015, and the application variables do not capture that change in the environment. The ranking is intact (OOT Gini 0.343). |
| 5.11 | **No change to the model.** The level is handled in the regulatory calibration phase: calibration to the long-run average default rate (~3.3%), plus an explicit margin of conservatism (MoC). | Regulation (CRR art. 179, EBA GL/2017/16) asks for an unbiased best estimate plus explicit, documented conservatism, not a model biased by design. Even after calibration to the LRA, a TTC PD is expected to underestimate high-default years such as 2016–2017; this is an argument for the MoC. |
| 5.12 | A confusion matrix is not used for calibration or validation. | Calibration is assessed on probabilities by group (deciles now; binomial/Jeffreys tests by rating grade in the validation phase). |

Chart: `reports/calibration_by_decile.png`.

---

## Open items / next steps

- [x] Calibration check by decile (done 2026-12-21: train/test ≈ 1, OOT ratio 1.30, level shift).
- [ ] (Optional) Test/OOT Gini of the 19-variable model, to quantify the parsimony trade-off out of sample.
- [ ] Scorecard points scaling (e.g. 600 points = 50:1 odds, PDO = 20).
- [ ] Regulatory calibration: long-run average (~3.3%), master scale / rating grades, MoC, PD floor.
- [ ] Challenger model (LightGBM) for comparison.
- [ ] Validation: Jeffreys / binomial tests per grade, PSI, benchmark against `sub_grade`.
- [ ] IRB capital (retail formula) and model documentation.
