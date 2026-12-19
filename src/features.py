import numpy as np
import pandas as pd


def add_derived_variables(df: pd.DataFrame) -> pd.DataFrame:
    """Add ratio and combined variables. Row-by-row, safe to apply to any sample."""
    columns_to_drop = ["fico_range_low", "fico_range_high"]
    df = df.copy()

    # Average FICO score (low and high differ by a fixed 4 points)
    df["fico_mean"] = (df["fico_range_low"] + df["fico_range_high"]) / 2

    # Ratios to income; income of 0 gives NaN instead of infinity
    income = df["annual_inc"].replace(0, np.nan)
    df["loan_to_income"] = df["loan_amnt"] / income
    df["revol_bal_to_income"] = df["revol_bal"] / income

    #Debt burden relative to income
    df["debt_ex_mort_to_income"] = df["total_bal_ex_mort"] / income
    df["total_debt_to_income"] = df["tot_cur_bal"] / income
    df["bc_limit_to_income"] = df["total_bc_limit"] / income

    #Credit behaviour
    df["open_acc_ratio"]= df["open_acc"] / df["total_acc"].replace(0, np.nan)
    df["recent_acc_ratio"] = df["acc_open_past_24mths"] / df["total_acc"].replace(0, np.nan)

    #signs of past probelms
    df["has_any_derog"]=((df["delinq_2yrs"]>0 )| (df["pub_rec"]>0) | (df["collections_12_mths_ex_med"]>0)).astype(int)
    # The two FICO bounds are replaced by fico_mean
    df = df.drop(columns=columns_to_drop)

    if "target" in df.columns:
        target = df.pop("target")
        df["target"] = target

    return df