"""Text analysis of VCDB incident summaries: TF-IDF classifiers for action categories and NMF topics."""
import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.decomposition import NMF

d = pd.read_csv("data/vcdb.csv", low_memory=False)
d = d[(d["timeline.incident.year"]>=2015)&(d["timeline.incident.year"]<=2024)&(d["summary"].fillna("").str.len()>30)].copy()
print("incidents with summaries:", len(d))
def anyof(p):
    c=[x for x in d.columns if x.startswith(p)]; return d[c].fillna(False).astype(bool).any(axis=1)
vec = TfidfVectorizer(stop_words="english", ngram_range=(1,2), min_df=5, max_features=20000, sublinear_tf=True)
Xt = vec.fit_transform(d["summary"])
cv = StratifiedKFold(5, shuffle=True, random_state=42)
res={}
for c in ["hacking","malware","social","misuse","error","physical"]:
    y=anyof(f"action.{c}.variety.").astype(int)
    auc=cross_val_score(LogisticRegression(max_iter=2000,C=3), Xt, y, cv=cv, scoring="roc_auc")
    f1=cross_val_score(LogisticRegression(max_iter=2000,C=3,class_weight="balanced"), Xt, y, cv=cv, scoring="f1")
    res[c]=(y.mean(), auc.mean(), auc.std(), f1.mean())
tab=pd.DataFrame(res,index=["prevalence","ROC-AUC","AUC sd","F1 (balanced)"]).T.round(3)
print(tab.to_string()); tab.to_csv("charts/text_classifier_results.csv")
y=anyof("action.hacking.variety.").astype(int)
lr=LogisticRegression(max_iter=2000,C=3).fit(Xt,y); terms=np.array(vec.get_feature_names_out())
print("\nTop terms for hacking:", ", ".join(terms[np.argsort(lr.coef_[0])[-12:][::-1]]))
print("Top terms against hacking:", ", ".join(terms[np.argsort(lr.coef_[0])[:12]]))
nmf=NMF(6, random_state=0, init="nndsvda", max_iter=400).fit(Xt)
print("\nNMF topics:")
for i,t in enumerate(nmf.components_): print(f" Topic {i+1}:", ", ".join(terms[np.argsort(t)[-8:][::-1]]))
tab["ROC-AUC"].sort_values().plot.barh(color="#7048e8",figsize=(5.5,3)); plt.axvline(.5,color="k",ls="--",lw=.8)
plt.title("Summary text -> action category (5-fold AUC)"); plt.tight_layout(); plt.savefig("charts/text_auc.png",dpi=160)
