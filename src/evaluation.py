import pandas as pd
import statsmodels.api as sm
from sklearn.metrics import roc_auc_score, roc_curve

def evaluate_model(model, X, y, variables):
    """Predict with an already-fitted model and return AUC, Gini and KS."""
    X_model = sm.add_constant(X[variables], has_constant="add")   # the WoE columns of `variables`
    predicted_pd = model.predict(X_model)                                 # predict with the fitted model
    auc =roc_auc_score(y, predicted_pd)
    gini = 2*auc - 1
    fpr, tpr, _ = roc_curve(y, predicted_pd)
    ks =  (tpr - fpr).max()                                            # maximum of tpr - fpr
    return {"auc": auc, "gini": gini, "ks": ks}