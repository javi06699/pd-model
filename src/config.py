"""Project configuration: role of each column in the modelling datasets."""

# Not model variables: identifiers, target and LC benchmark
ID_COLS = [
    "issue_d",      # used for sample splits and time analysis
    "target",       # 12-month default flag
    "grade",        # LC benchmark
    "sub_grade",    # LC benchmark
    "int_rate",     # LC benchmark
    "installment",  # LC benchmark (derived from int_rate)
]



# Candidate variables for binning
CATEGORICAL_VARS = [
    "home_ownership",
    "purpose",
    "verification_status",
]

NUMERICAL_VARS = [
    "acc_now_delinq",
    "acc_open_past_24mths",
    "annual_inc",
    "avg_cur_bal",
    "bc_limit_to_income",
    "bc_open_to_buy",
    "bc_util",
    "chargeoff_within_12_mths",
    "collections_12_mths_ex_med",
    "credit_history_months",
    "debt_ex_mort_to_income",
    "delinq_2yrs",
    "delinq_amnt",
    "dti",
    "emp_length",
    "fico_mean",
    "has_any_derog",
    "inq_last_6mths",
    "loan_amnt",
    "loan_to_income",
    "mo_sin_old_il_acct",
    "mo_sin_old_rev_tl_op",
    "mo_sin_rcnt_rev_tl_op",
    "mo_sin_rcnt_tl",
    "mort_acc",
    "mths_since_last_delinq",
    "mths_since_last_major_derog",
    "mths_since_last_record",
    "mths_since_recent_bc",
    "mths_since_recent_bc_dlq",
    "mths_since_recent_inq",
    "mths_since_recent_revol_delinq",
    "num_accts_ever_120_pd",
    "num_actv_bc_tl",
    "num_actv_rev_tl",
    "num_bc_sats",
    "num_bc_tl",
    "num_il_tl",
    "num_op_rev_tl",
    "num_rev_accts",
    "num_rev_tl_bal_gt_0",
    "num_sats",
    "num_tl_120dpd_2m",
    "num_tl_30dpd",
    "num_tl_90g_dpd_24m",
    "num_tl_op_past_12m",
    "open_acc",
    "open_acc_ratio",
    "pct_tl_nvr_dlq",
    "percent_bc_gt_75",
    "pub_rec",
    "pub_rec_bankruptcies",
    "recent_acc_ratio",
    "revol_bal",
    "revol_bal_to_income",
    "revol_util",
    "tax_liens",
    "term",
    "tot_coll_amt",
    "tot_cur_bal",
    "tot_hi_cred_lim",
    "total_acc",
    "total_bal_ex_mort",
    "total_bc_limit",
    "total_debt_to_income",
    "total_il_high_credit_limit",
    "total_rev_hi_lim",
]


FINAL_VARS=["recent_acc_ratio", "dti", "fico_mean", "inq_last_6mths", "loan_to_income", "purpose", "home_ownership", "term", "bc_util"]
