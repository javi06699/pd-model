import pandas as pd
import statsmodels.api as sm
from sklearn.metrics import roc_auc_score, roc_curve
import numpy as np

def evaluate_model(model, X, y, variables):
    """Predict with an already-fitted model and return AUC, Gini and KS."""
    X_model = sm.add_constant(X[variables], has_constant="add")   # the WoE columns of `variables`
    predicted_pd = model.predict(X_model)                                 # predict with the fitted model
    auc =roc_auc_score(y, predicted_pd)
    gini = 2*auc - 1
    fpr, tpr, _ = roc_curve(y, predicted_pd)
    ks =  (tpr - fpr).max()                                            # maximum of tpr - fpr
    return {"auc": auc, "gini": gini, "ks": ks}




def calibration_table(model, X, y, variables, n_bins=10):
    """Compare mean predicted PD with observed default rate by PD decile."""
    X_model = sm.add_constant(X[variables], has_constant="add")                       # same as in evaluate_model
    predicted_pd = model.predict(X_model) 
    df = pd.DataFrame({"predicted_pd": predicted_pd, "target": np.asarray(y)})
    df["decile"] = pd.qcut(predicted_pd, n_bins, labels=False, duplicates="drop")
    table = df.groupby("decile").agg(
        n=("target", "size"),
        predicted_pd=("predicted_pd","mean"),
        observed_rate=("target", "mean"),
    )
    table["ratio"] = table["observed_rate"]/ table["predicted_pd"]               # observed / predicted
    return table