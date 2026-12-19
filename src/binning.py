from optbinning import BinningProcess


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