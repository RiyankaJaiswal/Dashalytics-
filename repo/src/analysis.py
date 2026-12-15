import pandas as pd, numpy as np, sqlite3
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

df = pd.read_csv("data/datest_cyber.csv")
df.columns = ["country","year","attack_type","industry","loss_musd","users","source","vuln","defense","resolution_h"]

# ---- Cleaning checks ----
print("rows,cols:", df.shape)
print("missing:", int(df.isna().sum().sum()), "| duplicates:", int(df.duplicated().sum()))
print("loss range:", df.loss_musd.min(), df.loss_musd.max(), "| users:", df.users.min(), df.users.max(), "| resolution:", df.resolution_h.min(), df.resolution_h.max())
for c in ["country","attack_type","industry","source","vuln","defense"]:
    assert df[c].str.strip().eq(df[c]).all()
print("whitespace issues: 0")
q1,q3 = df.loss_musd.quantile([.25,.75]); iqr=q3-q1
print("IQR outliers in loss:", int(((df.loss_musd<q1-1.5*iqr)|(df.loss_musd>q3+1.5*iqr)).sum()))

# ---- SQL ----
con = sqlite3.connect(":memory:"); df.to_sql("incidents", con, index=False)
queries = {
"Q1 Total and average loss by attack type":
 "SELECT attack_type, COUNT(*) n, ROUND(SUM(loss_musd),1) total_loss, ROUND(AVG(loss_musd),2) avg_loss FROM incidents GROUP BY attack_type ORDER BY total_loss DESC",
"Q2 Loss by target industry":
 "SELECT industry, COUNT(*) n, ROUND(SUM(loss_musd),1) total_loss, ROUND(AVG(loss_musd),2) avg_loss FROM incidents GROUP BY industry ORDER BY total_loss DESC",
"Q3 Incidents and loss per year":
 "SELECT year, COUNT(*) n, ROUND(SUM(loss_musd),1) total_loss, ROUND(AVG(loss_musd),2) avg_loss FROM incidents GROUP BY year ORDER BY year",
"Q4 Loss by country":
 "SELECT country, COUNT(*) n, ROUND(SUM(loss_musd),1) total_loss, ROUND(AVG(loss_musd),2) avg_loss FROM incidents GROUP BY country ORDER BY total_loss DESC",
"Q5 Resolution time by defense mechanism":
 "SELECT defense, COUNT(*) n, ROUND(AVG(resolution_h),2) avg_hours FROM incidents GROUP BY defense ORDER BY avg_hours",
"Q6 Resolution time by vulnerability type":
 "SELECT vuln, COUNT(*) n, ROUND(AVG(resolution_h),2) avg_hours FROM incidents GROUP BY vuln ORDER BY avg_hours DESC",
"Q7 Affected users by attack type":
 "SELECT attack_type, SUM(users) total_users, ROUND(AVG(users)) avg_users FROM incidents GROUP BY attack_type ORDER BY total_users DESC",
"Q8 Industry x attack source (incident counts)":
 "SELECT industry, source, COUNT(*) n FROM incidents GROUP BY industry, source ORDER BY n DESC LIMIT 10",
"Q9 Top 5 costliest incidents":
 "SELECT country, year, attack_type, industry, loss_musd FROM incidents ORDER BY loss_musd DESC LIMIT 5",
"Q10 China 2018 incidents (check slide figure)":
 "SELECT COUNT(*) n, ROUND(SUM(loss_musd),2) total, ROUND(AVG(loss_musd),2) avg, MAX(loss_musd) max_single FROM incidents WHERE country='China' AND year=2018",
}
with open("sql/queries.sql","w") as f:
    for k,v in queries.items(): f.write(f"-- {k}\n{v};\n\n")
for k,v in queries.items():
    print("\n"+k); print(pd.read_sql(v,con).to_string(index=False))

# ---- Stats ----
print("\n--- ANOVA p-values (loss | resolution) ---")
for c in ["attack_type","industry","defense","vuln","source","country","year"]:
    pl = stats.f_oneway(*[g.loss_musd for _,g in df.groupby(c)]).pvalue
    pr = stats.f_oneway(*[g.resolution_h for _,g in df.groupby(c)]).pvalue
    kl = stats.kruskal(*[g.loss_musd for _,g in df.groupby(c)]).pvalue
    print(f"{c:12s} loss p={pl:.3f} (Kruskal {kl:.3f}) | resolution p={pr:.3f}")
print("\nSpearman correlations:")
print(df[["loss_musd","users","resolution_h"]].corr(method="spearman").round(3))
for col,lo,hi in [("loss_musd",df.loss_musd.min(),df.loss_musd.max()),("users",df.users.min(),df.users.max()),("resolution_h",1,72)]:
    print(col,"KS vs uniform p =",round(stats.kstest((df[col]-lo)/(hi-lo),"uniform").pvalue,3))

# ---- Charts ----
plt.rcParams.update({"figure.figsize":(6.5,3.6),"axes.spines.top":False,"axes.spines.right":False,"font.size":9})
def bar(s,title,ylabel,fn,color="#4c6ef5"):
    ax=s.plot.bar(color=color); ax.set_title(title); ax.set_ylabel(ylabel); ax.set_xlabel("")
    plt.xticks(rotation=30,ha="right"); plt.tight_layout(); plt.savefig("charts/"+fn,dpi=160); plt.close()
bar(df.groupby("attack_type").loss_musd.mean().sort_values(),"Average loss per incident by attack type","Million $","avg_loss_attack_type.png")
bar(df.groupby("industry").loss_musd.sum().sort_values(),"Total loss by target industry","Million $","total_loss_industry.png","#7048e8")
bar(df.groupby("defense").resolution_h.mean().sort_values(),"Average resolution time by defense mechanism","Hours","resolution_defense.png","#0ca678")
ax=df.groupby("year").loss_musd.sum().plot(marker="o",color="#e8590c"); ax.set_title("Total loss per year"); ax.set_ylabel("Million $"); ax.set_ylim(0)
plt.tight_layout(); plt.savefig("charts/loss_per_year.png",dpi=160); plt.close()
fig,axs=plt.subplots(1,3,figsize=(9,2.8))
for a,(c,t) in zip(axs,[("loss_musd","Loss (M$)"),("users","Affected users"),("resolution_h","Resolution (h)")]):
    a.hist(df[c],bins=20,color="#868e96"); a.set_title(t)
plt.tight_layout(); plt.savefig("charts/distributions.png",dpi=160); plt.close()
