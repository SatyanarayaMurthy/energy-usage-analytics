from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from common import export, require
def validate(d,columns,key,nonnegative,allow_null=()):
    require(d,columns)
    if d.empty:raise ValueError("Empty data")
    if d[[c for c in columns if c not in allow_null]].isna().any().any():raise ValueError("Unexpected missing value")
    if key and d[key].duplicated().any():raise ValueError("Duplicate primary key")
    for col in columns:
        if col not in allow_null and pd.api.types.is_numeric_dtype(d[col]) and not np.isfinite(d[col]).all():raise ValueError("Non-finite field: "+col)
    for col in nonnegative:
        if not pd.api.types.is_numeric_dtype(d[col]) or not np.isfinite(d[col]).all() or (d[col]<0).any():raise ValueError("Invalid numeric field: "+col)


def demo():
    r=np.random.default_rng(23);dates=pd.date_range("2026-01-01",periods=90)
    return pd.DataFrame([{"reading_id":f"{i}-{b}","date":str(date.date()),"building":b,"temperature":float(23+5*np.sin(i/15)+r.normal()),"kwh":float(max(5,base+8*np.sin(i/15)+r.normal(0,3))),"area_m2":area} for i,date in enumerate(dates) for b,base,area in [("A",95,300),("B",125,400),("C",80,220)]])
def analyze(d):
    validate(d,["reading_id","date","building","temperature","kwh","area_m2"],"reading_id",["kwh","area_m2"])
    for col in ['temperature']:
        if not pd.api.types.is_numeric_dtype(d[col]) or not np.isfinite(d[col].dropna()).all():raise ValueError("Invalid numeric field: "+col)
    d=d.copy();d.date=pd.to_datetime(d.date); 
    if (d.area_m2<=0).any() or d.duplicated(["building","date"]).any():raise ValueError("Invalid area or duplicate building-day")
    d["intensity"]=d.kwh/d.area_m2;d["weekday"]=d.date.dt.day_name();d["day"]=d.date.dt.strftime("%Y-%m-%d")
    daily=d.groupby("day").agg(kwh=("kwh","sum")).reset_index()
    build=d.groupby("building").agg(total_kwh=("kwh","sum"),avg_daily_intensity=("intensity","mean")).reset_index()
    week=d.groupby("weekday").agg(mean_kwh=("kwh","mean")).reset_index()
    cards={"Readings":len(d),"Total kWh":round(float(d.kwh.sum()),2),"Peak daily kWh":round(float(daily.kwh.max()),2),"Buildings":int(d.building.nunique())}
    return cards,{"daily":daily,"building":build,"weekday":week},[("Daily consumption","daily","day","kwh","line"),("Energy intensity","building","building","avg_daily_intensity","bar"),("Daily pattern","weekday","weekday","mean_kwh","bar")],d

TITLE='Building Energy Usage Analytics'
GOAL='Profile daily consumption, peak loads, temperature association and building efficiency.'
NOTES='Daily synthetic readings, not power-grid predictions. Area-normalized intensity is not a certified audit.'

def run(d,out,source):
    cards,tables,charts,clean=analyze(d)
    return export(TITLE,GOAL,source,cards,tables,charts,[NOTES,"Inspect the exported tables and reconcile totals before drawing conclusions."],out,{"source_rows":clean,**tables})
if __name__=="__main__":
    p=argparse.ArgumentParser(description=GOAL)
    p.add_argument("--input",type=Path,help="CSV matching the sample schema")
    p.add_argument("--out",type=Path,default=Path("output"))
    p.add_argument("--write-demo",type=Path,help="Write reproducible synthetic input CSV")
    a=p.parse_args()
    d=pd.read_csv(a.input) if a.input else demo()
    if a.write_demo:
        a.write_demo.parent.mkdir(parents=True,exist_ok=True);demo().to_csv(a.write_demo,index=False)
    run(d,a.out,"User-supplied CSV (not independently verified)" if a.input else "Deterministic synthetic demonstration; not historical observations")
