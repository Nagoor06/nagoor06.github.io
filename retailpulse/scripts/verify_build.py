#!/usr/bin/env python3
"""Reconcile published aggregates with order-level SQLite fact."""
import json,sqlite3,pathlib,math
ROOT=pathlib.Path(__file__).resolve().parents[1]
d=json.loads((ROOT/'web/summary.json').read_text())
conn=sqlite3.connect(ROOT/'data/processed/olist_analytics.sqlite')
count=conn.execute("select count(*),count(distinct order_id),sum(late),sum(status='canceled') from order_fact").fetchone()
assert count==(d['overall']['orders'],d['overall']['orders'],d['overall']['late'],d['overall']['cancelled']),count
for key in ('orders','late','eligible_deliveries','cancelled'):
 assert sum(x[key] for x in d['monthly'])==d['overall'][key],('monthly',key)
 assert sum(x[key] for x in d['states'])==d['overall'][key],('states',key)
 assert sum(x[key] for x in d['segments'])==d['overall'][key],('segments',key)
assert len(d['segments'])==len(set((x['month'],x['state']) for x in d['segments']))
assert abs(sum(x['gmv_brl'] for x in d['monthly'])-d['overall']['gmv_brl'])<.08
assert d['period']['first']<d['period']['last']
print(f"PASS: {count[0]:,} order rows; all month/state/segment count reconciliations, monetary totals and dates valid")
