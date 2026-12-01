#!/usr/bin/env python3
"""Verify committed pre-aggregated public JSON without original Kaggle CSVs."""
import pathlib,json
p=pathlib.Path(__file__).resolve().parents[1]/'web'/'summary.json'
d=json.loads(p.read_text())
for group in ('monthly','states','segments'):
 for k in ('orders','late','eligible_deliveries','cancelled'):
  assert sum(int(x[k]) for x in d[group])==d['overall'][k],(group,k)
assert len(set((x['month'],x['state']) for x in d['segments']))==len(d['segments'])
assert d['overall']['orders']>0
assert abs(d['overall']['late_rate_pct']-100*d['overall']['late']/d['overall']['eligible_deliveries'])<.011
print('PASS: published aggregate reconciliation',d['overall']['orders'],'orders')
