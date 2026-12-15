"""Improved model: predict confirmed data disclosure in real breaches (VCDB).
Changes from v1: no 'year' feature (it confounds with data-collection changes), a time-based split
(train 2015-2020, test 2021-2024), gradient boosting, permutation importance and calibration."""
import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss
from sklearn.inspection import permutation_importance
from sklearn.calibration import calibration_curve

d = pd.read_csv("data/vcdb.csv", low_memory=False)
d = d[(d["timeline.incident.year"]>=2015)&(d["timeline.incident.year"]<=2024)].copy()
def anyof(p):
    c=[x for x in d.columns if x.startswith(p)]; return d[c].fillna(False).astype(bool).any(axis=1)
X = pd.DataFrame(index=d.index)
for c in ["hacking","malware","social","misuse","error","physical"]: X["action_"+c]=anyof(f"action.{c}.variety.").astype(int)
for a in ["external","internal","partner"]: X["actor_"+a]=anyof(f"actor.{a}.variety.").astype(int)
sector=d["victim.industry2"].astype(str).str.replace(r"\.0$","",regex=True)
for s in sector.value_counts().head(8).index: X["sector_"+s]=(sector==s).astype(int)
y = d["attribute.confidentiality.data_disclosure.Yes"].fillna(False).astype(bool).astype(int)
tr = d["timeline.incident.year"]<=2020; te = ~tr
print(f"train n={tr.sum()} (positive {y[tr].mean():.3f}) | test n={te.sum()} (positive {y[te].mean():.3f})")
models = {
 "Logistic regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
 "Random forest": RandomForestClassifier(300, min_samples_leaf=5, random_state=42, n_jobs=-1),
 "Gradient boosting": HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=200, random_state=42),
}
rows=[]; probs={}
for n,m in models.items():
    m.fit(X[tr],y[tr]); p=m.predict_proba(X[te])[:,1]; probs[n]=p
    rows.append([n, roc_auc_score(y[te],p), average_precision_score(y[te],p), brier_score_loss(y[te],p)])
base = y[te].mean()
rows.append(["Baseline (train prevalence)", 0.5, base, brier_score_loss(y[te], np.full(te.sum(), y[tr].mean()))])
res = pd.DataFrame(rows, columns=["Model","ROC-AUC","Avg precision","Brier score"]).round(3)
print(res.to_string(index=False))
res.to_csv("charts/model_v2_results.csv", index=False)
best = max(models, key=lambda n: roc_auc_score(y[te], probs[n])); print("Best on test:", best)
pi = permutation_importance(models[best], X[te], y[te], scoring="roc_auc", n_repeats=20, random_state=0)
imp = pd.Series(pi.importances_mean, index=X.columns).sort_values(ascending=False)
print("\nPermutation importance (drop in test AUC):"); print(imp.head(8).round(4).to_string())
fig,ax=plt.subplots(1,2,figsize=(9,3.4))
imp.head(8).sort_values().plot.barh(ax=ax[0],color="#0ca678"); ax[0].set_title("Permutation importance (test AUC drop)")
for n,p in probs.items():
    f,m=calibration_curve(y[te],p,n_bins=8,strategy="quantile"); ax[1].plot(m,f,marker="o",label=n)
ax[1].plot([0,1],[0,1],"k--",lw=.8); ax[1].set_xlabel("Predicted"); ax[1].set_ylabel("Observed"); ax[1].set_title("Calibration"); ax[1].legend(fontsize=7)
plt.tight_layout(); plt.savefig("charts/model_v2.png",dpi=160)
