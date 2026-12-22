"""Shared, small dashboard and reproducible reporting utilities."""
from pathlib import Path
import json, sqlite3, html
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent

def require(df, columns):
    missing = sorted(set(columns)-set(df.columns))
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))

def ratio(a,b):
    return float(a/b) if b else 0.0

def pct(a,b):
    return round(100*ratio(a,b),2)

def read_table(path):
    path=Path(path)
    return pd.read_excel(path) if path.suffix.lower()=='.xlsx' else pd.read_csv(path)

def database(path, tables):
    with sqlite3.connect(path) as con:
        for name, frame in tables.items():
            frame.to_sql(name, con, index=False, if_exists='replace')

def export(title, subtitle, source, cards, tables, charts, insights, out, db_tables=None):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    for name, frame in tables.items():
        frame.to_csv(out/(name+'.csv'),index=False)
    if db_tables is not None:
        database(out/'analysis.sqlite',db_tables)
    payload={'title':title,'subtitle':subtitle,'source':source,'cards':cards,'insights':insights,
             'tables':{k:{'columns':list(v.columns),'rows':json.loads(v.head(500).to_json(orient='values',date_format='iso')),'count':len(v)} for k,v in tables.items()},
             'charts':[{'title':label,'table':name,'x':x,'y':y,'kind':kind} for label,name,x,y,kind in charts]}
    (out/'summary.json').write_text(json.dumps({k:v for k,v in payload.items() if k not in ['tables','charts']},indent=2,default=str),encoding='utf-8')
    template=(ROOT/'dashboard_template.html').read_text(encoding='utf-8')
    # Escape script end tokens in arbitrary source data, use DOM textContent for all rendering.
    (out/'dashboard.html').write_text(template.replace('__PAYLOAD__',json.dumps(payload,default=str).replace('<','\\u003c')),encoding='utf-8')
    lines=['# '+title,'',subtitle,'','**Data source:** '+source,'','## Key metrics','']
    lines.extend('- **'+str(k)+':** '+str(v) for k,v in cards.items())
    lines+=['','## Findings and recommendations','']+['- '+x for x in insights]
    (out/'report.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return payload
