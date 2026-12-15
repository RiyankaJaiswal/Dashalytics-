"""Second real dataset: CISA Known Exploited Vulnerabilities (KEV) catalogue, joined by year to VCDB."""
import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
k = pd.read_csv("data/kev.csv"); k["dateAdded"]=pd.to_datetime(k["dateAdded"]); k["year"]=k.dateAdded.dt.year
print("KEV rows:", len(k), "| first added:", k.dateAdded.min().date(), "| duplicates CVE:", int(k.cveID.duplicated().sum()), "| missing vendor:", int(k.vendorProject.isna().sum()))
k["ransom"]=k.knownRansomwareCampaignUse.eq("Known")
yr=k.groupby("year").agg(added=("cveID","count"), ransomware_pct=("ransom",lambda s: round(s.mean()*100,1)))
print("\nBy year:"); print(yr.to_string())
print("\nTop vendors:"); print(k.vendorProject.value_counts().head(8).to_string())
cw=k.cwes.dropna().str.split(",").explode().str.strip(); print("\nTop CWEs:"); print(cw.value_counts().head(6).to_string())
v = pd.read_csv("data/vcdb.csv", low_memory=False, usecols=lambda c: c=="timeline.incident.year" or c.startswith("action.hacking.variety."))
hv=v[[c for c in v.columns if c.startswith("action.hacking")]].fillna(False).astype(bool).any(axis=1)
vy=v.assign(h=hv).groupby("timeline.incident.year").agg(vcdb_incidents=("h","size"), vcdb_hacking=("h","sum"))
j=yr.join(vy, how="inner"); j["hacking_share_pct"]=(j.vcdb_hacking/j.vcdb_incidents*100).round(1)
print("\nKEV joined to VCDB by year (overlap only):"); print(j.to_string()); j.to_csv("charts/kev_vcdb_join.csv")
print("overlapping years:", len(j), "(too few for a meaningful correlation test)")
fig,ax=plt.subplots(figsize=(6,3.2)); yr.added.plot.bar(ax=ax,color="#e8590c"); ax.set_ylabel("CVEs added"); ax.set_title("CISA KEV: vulnerabilities added per year")
ax2=ax.twinx(); ax2.plot(range(len(yr)), yr.ransomware_pct, color="k", marker="o"); ax2.set_ylabel("% known ransomware use"); plt.tight_layout(); plt.savefig("charts/kev_per_year.png",dpi=160)
