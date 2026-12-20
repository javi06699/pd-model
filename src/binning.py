from optbinning import BinningProcess
import pandas as pd



def fit_binning_process(X, y, numerical_vars, categorical_vars,
                        min_bin_size=0.05, max_n_bins=8):
    """Fit optimal binning for all candidate variables. Fit on train only."""
    fit_params = {c:{"monotonic_trend": "auto_asc_desc"} for c in numerical_vars}    # monotonic trend for each numerical variable

    binning_process = BinningProcess(
        variable_names=numerical_vars + categorical_vars,
        categorical_variables=categorical_vars,
        min_bin_size=min_bin_size,
        max_n_bins=max_n_bins,
        binning_fit_params=fit_params,
    )
    binning_process.fit(X, y)
    return binning_process




def bin_stability_table(variable, samples):
    """Default rate per bin of `variable` in each sample.

    samples: dict like {"train": (bins_df, y), "test": (bins_df, y), "oot": (bins_df, y)},
    where bins_df comes from binning_process.transform(..., metric="indices").
    """
    rates = {}
    for sample_name, (bins_df, y) in samples.items():
        rates[sample_name] = y.groupby(bins_df[variable].to_numpy()).mean()

    return pd.concat(rates, axis=1)



def apply_binning(binning_process, X, metric="woe"):
    """Apply a fitted binning to X.

    Missing and special values receive the value learned for their own group
    (e.g. the WoE of the Missing bin), instead of optbinning's default of 0.

    Parameters
    ----------
    binning_process : fitted optbinning.BinningProcess
    X : pd.DataFrame with the same variables used to fit the binning
    metric : "woe", "indices", "bins" or "event_rate"
    """
    return binning_process.transform(
        X,
        metric=metric,
        metric_missing="empirical",
        metric_special="empirical",
    )