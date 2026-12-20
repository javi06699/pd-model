import pandas as pd
import statsmodels.api as sm
from sklearn.metrics import roc_auc_score


def model_gini(X, y, variables):
    """Fit a logistic regression on `variables` and return its Gini on the same data."""
    X_model = sm.add_constant(X[variables])                      # the selected columns, with the constant
    model =  sm.Logit(y, X_model).fit(disp=False)                       # sm.Logit(...).fit(disp=False)
    predicted_pd = model.predict(X_model)                 # the model's predictions on X_model
    auc = roc_auc_score(y, predicted_pd)
    gini=2*auc-1
    return gini                       # Gini from the AUC




def forward_selection(X, y, candidates, min_gain=0.005):
    selected = []
    remaining = list(candidates)
    current_gini = 0.0
    steps = []

    return 