"""Compare the project dataset (synthetic-looking) with real breach data from VCDB.
VCDB: https://github.com/vz-risk/VCDB (VERIS Community Database). Run after unzipping data/csv/vcdb.csv.zip."""
import pandas as pd, numpy as np, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

VCDB = sys.argv[1] if len(sys.argv)>1 else "data/vcdb.csv"
real = pd.read_csv(VCDB, low_memory=False)
syn = pd.read_csv("data/datest_cyber.csv")
L = "Financial Loss (in Million $)"

# 1) Real loss amounts (USD only, positive)
usd = real.loc[(real["impact.iso_currency_code.USD"]==True) & (real["impact.overall_amount"]>0), "impact.overall_amount"]
print("Real incidents with USD loss:", len(usd))
print(usd.describe(percentiles=[.5,.9,.99]).round(0).to_string())
print("skew real:", round(stats.skew(usd),1), "| skew synthetic:", round(stats.skew(syn[L]),2))
top1 = usd.sort_values(ascending=False).head(max(1,len(usd)//100)).sum()/usd.sum()
print("share of total loss from top 1% of real incidents:", round(top1*100,1), "%")
lg = np.log10(usd)
print("Shapiro on log10(real loss) p =", round(stats.shapiro(lg.sample(min(len(lg),5000),random_state=0))[1],4), "(approx. log-normal if large)")
print("KS real loss vs uniform p =", stats.kstest((usd-usd.min())/(usd.max()-usd.min()),"uniform").pvalue)

# 2) Real incident pattern types and sectors (2015-2024)
r = real[(real["timeline.incident.year"]>=2015)&(real["timeline.incident.year"]<=2024)].copy()
cats = ["hacking","malware","social","misuse","error","physical","environmental"]
for c in cats:
    cc=[x for x in r.columns if x.startswith(f"action.{c}.variety.")]
    r[c]=r[cc].fillna(False).astype(bool).any(axis=1)
share = r[cats].mean().sort_values(ascending=False)*100
print("\nShare of real incidents (2015-2024) by action category (%):"); print(share.round(1).to_string())
names={"62":"Healthcare","92":"Public admin","61":"Education","52":"Finance","44":"Retail","45":"Retail","51":"Information","54":"Professional svcs","72":"Accommodation/food","31":"Manufacturing","32":"Manufacturing","33":"Manufacturing"}
top = r["victim.industry2"].astype(str).str.replace(r"\.0$","",regex=True).map(lambda x: names.get(x,"Other")).value_counts()
print("\nReal incidents 2015-2024 by sector (mapped NAICS):"); print(top.to_string())
print("\nReal incidents per year:"); print(r["timeline.incident.year"].value_counts().sort_index().to_string())
# Chi-square: are real sectors evenly spread (as in the synthetic data)?
obs = top.drop("Other",errors="ignore")
print("\nChi-square of real sector counts vs equal spread: p =", stats.chisquare(obs).pvalue)
print("Chi-square of synthetic industry counts vs equal spread: p =", round(stats.chisquare(syn["Target Industry"].value_counts()).pvalue,3))

# Figures
fig,ax=plt.subplots(1,2,figsize=(9,3.2))
ax[0].hist(syn[L],bins=25,color="#868e96"); ax[0].set_title("Project dataset: loss ($M)\n(flat = uniform)")
ax[1].hist(np.log10(usd),bins=25,color="#e8590c"); ax[1].set_title("Real VCDB: log10 loss (USD)\n(bell shape = heavy-tailed)")
plt.tight_layout(); plt.savefig("charts/real_vs_synthetic_loss.png",dpi=160); plt.close()
share.sort_values().plot.barh(color="#4c6ef5",figsize=(6,3.2)); plt.title("Real incidents 2015-2024 by action category (%)")
plt.tight_layout(); plt.savefig("charts/real_action_share.png",dpi=160); plt.close()
