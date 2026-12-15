"""Predict whether a real breach (VCDB) led to confirmed data disclosure.
Compares a majority-class baseline, logistic regression and random forest with stratified 5-fold CV."""
import pandas as pd, numpy as np, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.dummy import DummyClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

VCDB = sys.argv[1] if len(sys.argv)>1 else "data/vcdb.csv"
d = pd.read_csv(VCDB, low_memory=False)
d = d[(d["timeline.incident.year"]>=2015)&(d["timeline.incident.year"]<=2024)].copy()

def anyof(prefix):
    cols=[c for c in d.columns if c.startswith(prefix)]
    return d[cols].fillna(False).astype(bool).any(axis=1)

X = pd.DataFrame(index=d.index)
for c in ["hacking","malware","social","misuse","error","physical"]:
    X["action_"+c] = anyof(f"action.{c}.variety.").astype(int)
for a in ["external","internal","partner"]:
    X["actor_"+a] = anyof(f"actor.{a}.variety.").astype(int)
sector = d["victim.industry2"].astype(str).str.replace(r"\.0$","",regex=True)
top = sector.value_counts().head(8).index
for s in top: X["sector_"+s] = (sector==s).astype(int)
X["year"] = d["timeline.incident.year"]

y = d["attribute.confidentiality.data_disclosure.Yes"].fillna(False).astype(bool).astype(int)
print("Incidents:", len(y), "| confirmed disclosure:", y.sum(), f"({y.mean()*100:.1f}%)")

cv = StratifiedKFold(5, shuffle=True, random_state=42)
models = {
 "Baseline (majority)": DummyClassifier(strategy="most_frequent"),
 "Logistic regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, class_weight="balanced")),
 "Random forest": RandomForestClassifier(300, min_samples_leaf=5, class_weight="balanced", random_state=42, n_jobs=-1),
}
rows=[]
for n,m in models.items():
    s = cross_validate(m, X, y, cv=cv, scoring=["accuracy","f1","roc_auc"])
    rows.append([n]+[f"{s['test_'+k].mean():.3f} ± {s['test_'+k].std():.3f}" for k in ["accuracy","f1","roc_auc"]])
res = pd.DataFrame(rows, columns=["Model","Accuracy","F1","ROC-AUC"])
print(res.to_string(index=False))

rf = models["Random forest"].fit(X,y)
imp = pd.Series(rf.feature_importances_, index=X.columns).sort_values(ascending=False)
print("\nTop RF feature importances:"); print(imp.head(8).round(3).to_string())
lr = models["Logistic regression"].fit(X,y)
coef = pd.Series(lr[-1].coef_[0], index=X.columns).sort_values()
print("\nLogistic coefficients (standardised), most negative / positive:")
print(pd.concat([coef.head(4),coef.tail(4)]).round(2).to_string())
imp.head(10).sort_values().plot.barh(color="#0ca678", figsize=(6,3.4)); plt.title("Random forest feature importance (top 10)")
plt.tight_layout(); plt.savefig("charts/model_feature_importance.png", dpi=160)
