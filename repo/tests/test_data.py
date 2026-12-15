import pandas as pd, pytest, os
RAW="data/datest_cyber.csv"
def raw(): return pd.read_csv(RAW)
def test_shape_and_columns():
    d=raw(); assert d.shape==(3000,10)
def test_no_missing_or_duplicates():
    d=raw(); assert d.isna().sum().sum()==0 and d.duplicated().sum()==0
def test_ranges():
    d=raw(); assert d["Financial Loss (in Million $)"].between(0.5,100).all()
    assert d["Incident Resolution Time (in Hours)"].between(1,72).all()
    assert d["Year"].between(2015,2024).all() and (d["Number of Affected Users"]>0).all()
def test_labels_clean():
    d=raw()
    for c in d.select_dtypes("object"): assert (d[c]==d[c].str.strip()).all()
def test_star_schema_integrity():
    f=pd.read_csv("powerbi/star_schema/fact_incidents.csv")
    assert len(f)==3000 and f.incident_id.is_unique
    for name,key in [("country","country_key"),("attack_type","attack_type_key"),("industry","industry_key"),("source","source_key"),("vuln","vuln_key"),("defense","defense_key"),("year","year_key")]:
        dim=pd.read_csv(f"powerbi/star_schema/dim_{name}.csv"); assert dim[key].is_unique
        assert f[key].isin(dim[key]).all() and f[key].notna().all()
def test_totals_match():
    f=pd.read_csv("powerbi/star_schema/fact_incidents.csv")
    assert abs(f.loss_musd.sum()-raw()["Financial Loss (in Million $)"].sum())<1e-6
