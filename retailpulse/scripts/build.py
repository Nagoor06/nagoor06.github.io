#!/usr/bin/env python3
"""Olist -> SQLite + summary.json; no fabricated business figures.
Supply original CSVs from https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
"""
import argparse,csv,datetime as dt,json,pathlib,sqlite3,collections,statistics
ROOT=pathlib.Path(__file__).resolve().parents[1]
RAW=ROOT/'data'/'raw';OUT=ROOT/'data'/'processed';WEB=ROOT/'web'
FILES=['olist_orders_dataset.csv','olist_order_items_dataset.csv','olist_customers_dataset.csv','olist_order_reviews_dataset.csv']
def read(p):
 with p.open(encoding='utf-8-sig',newline='') as f:
  yield from csv.DictReader(f)
def date(s):
 try:return dt.datetime.fromisoformat(s.strip()) if s else None
 except (ValueError,AttributeError):return None
def money(x):
 try:return float(x)
 except (ValueError,TypeError):return 0.
def aggregate(raw=RAW,output=WEB):
 raw=pathlib.Path(raw);output=pathlib.Path(output)
 missing=[p for p in FILES if not (raw/p).exists()]
 if missing:raise FileNotFoundError('Missing Kaggle files: '+', '.join(missing)+'. Download original CSV files from https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce')
 customers={r['customer_id']:{'state':r.get('customer_state','Unknown'),'city':r.get('customer_city','')} for r in read(raw/FILES[2])}
 orders={}
 duplicates=0;invalid=0
 for r in read(raw/FILES[0]):
  oid=r.get('order_id','')
  if not oid or oid in orders:
   duplicates+=1;continue
  purchased=date(r.get('order_purchase_timestamp'))
  if not purchased:invalid+=1;continue
  delivered=date(r.get('order_delivered_customer_date'));promised=date(r.get('order_estimated_delivery_date'))
  c=customers.get(r.get('customer_id'),{})
  orders[oid]={'id':oid,'month':purchased.strftime('%Y-%m'),'date':purchased.strftime('%Y-%m-%d'),'year':purchased.year,'status':r.get('order_status','unknown'),'state':c.get('state','Unknown'),'city':c.get('city',''),'delivered': bool(delivered),'late':bool(delivered and promised and delivered>promised),'delay_days':(delivered-promised).days if delivered and promised else None,'delivery_days':(delivered-purchased).days if delivered else None,'price':0.,'freight':0.,'items':0,'has_review':False,'review_score':None}
 orphan_items=0
 for r in read(raw/FILES[1]):
  o=orders.get(r.get('order_id'))
  if o:
   o['price']+=money(r.get('price'));o['freight']+=money(r.get('freight_value'));o['items']+=1
  else:orphan_items+=1
 review_scores=collections.defaultdict(list)
 for r in read(raw/FILES[3]):
  try:score=int(r['review_score'])
  except (ValueError,KeyError,TypeError):continue
  if 1<=score<=5:review_scores[r['order_id']].append(score)
 for oid,scores in review_scores.items():
  if oid in orders:
   orders[oid]['review_score']=sum(scores)/len(scores);orders[oid]['has_review']=True
 rows=list(orders.values())
 if not rows:raise ValueError('No valid orders in input')
 groups=collections.defaultdict(list)
 for o in rows:groups[(o['month'],o['state'])].append(o)
 def calculate(rr):
  n=len(rr);delivered=[x for x in rr if x['delivered']];late=[x for x in delivered if x['delay_days'] is not None];reviewed=[x['review_score'] for x in rr if x['review_score'] is not None]
  return {'orders':n,'gmv_brl':round(sum(o['price']+o['freight'] for o in rr),2),'product_value_brl':round(sum(o['price'] for o in rr),2),'cancelled':sum(o['status']=='canceled' for o in rr),'cancel_rate_pct':round(100*sum(o['status']=='canceled' for o in rr)/n,2) if n else None,'delivered':len(delivered),'eligible_deliveries':len(late),'late':sum(o['late'] for o in late),'late_rate_pct':round(100*sum(o['late'] for o in late)/len(late),2) if late else None,'mean_review':round(sum(reviewed)/len(reviewed),2) if reviewed else None,'reviewed':len(reviewed),'mean_delivery_days':round(statistics.mean(x['delivery_days'] for x in delivered if x['delivery_days'] is not None),1) if any(x['delivery_days'] is not None for x in delivered) else None}
 monthly=[]
 for m in sorted(set(o['month'] for o in rows)):
  mrows=[o for o in rows if o['month']==m]
  monthly.append({'month':m,**calculate(mrows)})
 states=[]
 for state in sorted(set(o['state'] for o in rows)):
  srows=[o for o in rows if o['state']==state]
  states.append({'state':state,**calculate(srows)})
 segments=[{'month':m,'state':s,**calculate(rs)} for (m,s),rs in sorted(groups.items())]
 output.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
 data={'source':'Olist Brazilian E-Commerce Public Dataset (Kaggle)','source_url':'https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce','period':{'first':min(o['date'] for o in rows),'last':max(o['date'] for o in rows)},'generated_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'definition':'Product value is sum of item prices. GMV proxy adds freight; payments are not double counted. Late delivery denominator: delivered orders with an estimated date. Rates grouped by PURCHASE month. Canceled rate is based on status=canceled. 2016-2018 historical data.','quality':{'valid_orders':len(rows),'duplicate_or_missing_ids':duplicates,'invalid_purchase_dates':invalid,'orphan_order_items':orphan_items,'customers':len(customers),'reviewed_orders':sum(o['has_review'] for o in rows)},'overall':calculate(rows),'monthly':monthly,'states':states,'segments':segments}
 # Investigate the highest-delay substantial purchase cohort, with follow-up comparison groups.
 candidates=[x for x in monthly if x['eligible_deliveries']>=500]
 if candidates:
  spike=max(candidates,key=lambda x:x['late_rate_pct'] or 0)
  srows=sorted([x for x in segments if x['month']==spike['month']],key=lambda x:-x['late'])
  data['investigation']={'cohort':spike,'top_states_by_late_count':srows[:8],
    'prior_month':next((x for x in monthly if x['month']<spike['month'] and x['eligible_deliveries']>=500),None)}
  prior_candidates=[x for x in monthly if x['month']<spike['month'] and x['eligible_deliveries']>=500]
  later_candidates=[x for x in monthly if x['month']>spike['month'] and x['eligible_deliveries']>=500]
  data['investigation']['prior_month']=prior_candidates[-1] if prior_candidates else None
  data['investigation']['next_month']=later_candidates[0] if later_candidates else None
 # Keep fixture executions isolated: never overwrite the main order-level database.
 db_dir=OUT if output.resolve()==WEB.resolve() else output.parent/'data'/'processed'
 db_dir.mkdir(parents=True,exist_ok=True)
 (output/'summary.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf8')
 db=sqlite3.connect(db_dir/'olist_analytics.sqlite');db.execute('DROP TABLE IF EXISTS order_fact');db.execute('CREATE TABLE order_fact(order_id TEXT PRIMARY KEY, order_month TEXT, purchase_date TEXT, state TEXT, status TEXT, item_count INTEGER, product_value_brl REAL, freight_brl REAL, delivered INTEGER, late INTEGER, late_days INTEGER, delivery_days INTEGER, review_score REAL)')
 db.executemany('INSERT INTO order_fact VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',[(o['id'],o['month'],o['date'],o['state'],o['status'],o['items'],round(o['price'],2),round(o['freight'],2),int(o['delivered']),int(o['late']),o['delay_days'],o['delivery_days'],o['review_score']) for o in rows]);db.execute('CREATE INDEX IF NOT EXISTS idx_order_month ON order_fact(order_month)');db.execute('CREATE INDEX IF NOT EXISTS idx_order_state ON order_fact(state)');db.commit();db.close()
 print('Generated web/summary.json from',len(rows),'real Kaggle Olist orders; SQLite fact table saved.')
 return data
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--raw',type=pathlib.Path,default=RAW);p.add_argument('--web',type=pathlib.Path,default=WEB);a=p.parse_args();aggregate(a.raw,a.web)