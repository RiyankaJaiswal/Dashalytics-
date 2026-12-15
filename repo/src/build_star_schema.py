"""Build a star schema (CSV files) for Power BI from the project dataset, plus real-data summary tables."""
import pandas as pd, os
os.makedirs("powerbi/star_schema", exist_ok=True)
df = pd.read_csv("data/datest_cyber.csv")
df.columns=["country","year","attack_type","industry","loss_musd","users","source","vuln","defense","resolution_h"]
def dim(col, name):
    t=pd.DataFrame({col:sorted(df[col].unique())}); t.insert(0, name+"_key", range(1,len(t)+1)); return t
dims={"country":dim("country","country"),"attack_type":dim("attack_type","attack_type"),"industry":dim("industry","industry"),
      "source":dim("source","source"),"vuln":dim("vuln","vuln"),"defense":dim("defense","defense"),"year":dim("year","year")}
fact=df.copy(); fact.insert(0,"incident_id",range(1,len(fact)+1))
for c,t in dims.items():
    fact=fact.merge(t,on=c,how="left").drop(columns=[c]) if c!="year" else fact.merge(t,on="year",how="left")
fact=fact.rename(columns={"year":"year_value"}).drop(columns=["year_value"])
for c,t in dims.items(): t.to_csv(f"powerbi/star_schema/dim_{c}.csv",index=False)
fact.to_csv("powerbi/star_schema/fact_incidents.csv",index=False)
print("fact rows:",len(fact),"| dims:",{k:len(v) for k,v in dims.items()})
if os.path.exists("data/vcdb.csv"):
    v=pd.read_csv("data/vcdb.csv",low_memory=False)
    v=v[(v["timeline.incident.year"]>=2015)&(v["timeline.incident.year"]<=2024)]
    out=[]
    for c in ["hacking","malware","social","misuse","error","physical"]:
        cols=[x for x in v.columns if x.startswith(f"action.{c}.variety.")]
        m=v[cols].fillna(False).astype(bool).any(axis=1)
        out.append(v.assign(m=m).groupby("timeline.incident.year").m.sum().rename(c))
    pd.concat(out,axis=1).reset_index().rename(columns={"timeline.incident.year":"year"}).to_csv("powerbi/star_schema/real_vcdb_by_year_action.csv",index=False)
    print("wrote real_vcdb_by_year_action.csv")
