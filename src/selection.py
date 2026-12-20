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
    while remaining:
        ginis={}
        for candidate in remaining:
            ginis[candidate]=model_gini(X, y, selected + [candidate])

        best_var = max(ginis, key=ginis.get)
        best_gini = ginis[best_var]

        gain=best_gini- current_gini
        if gain < min_gain:
            break
        selected.append(best_var)
        remaining.remove(best_var)
        current_gini=best_gini
        steps.append({"step": len(selected), "variable": best_var, "gini": best_gini, "gain": gain})
    return selected, pd.DataFrame(steps)