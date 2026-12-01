#!/usr/bin/env python3
"""Build a real-data Olist Excel report using artifact_tool only.
All KPI rates are Excel formulas; source rows come from verified order-level aggregates.
"""
from pathlib import Path
import json
from artifact_tool import Workbook, SpreadsheetFile
R=Path(__file__).resolve().parents[1]
d=json.loads((R/'web/summary.json').read_text())
wb=Workbook.create()
NAVY='#173C53'; TEAL='#087F79'; WHITE='#FFFFFF'; INK='#21344A'; PALE='#ECF5F4';MUTED='#66788C'
def title(s,text,end='I',subtitle=None):
 s.merge_cells(f'A1:{end}2')
 s.get_range('A1').values=[[text]]
 s.get_range(f'A1:{end}2').format={'fill':NAVY,'font':{'bold':True,'color':WHITE,'size':20},'vertical_alignment':'center','row_height':26}
 if subtitle:
  s.merge_cells(f'A3:{end}3')
  s.get_range('A3').values=[[subtitle]]
  s.get_range(f'A3:{end}3').format={'font':{'color':MUTED},'row_height':25}
def header(s,n,row=5):
 r=s.get_range_by_indexes(row-1,0,1,n);r.format={'fill':TEAL,'font':{'color':WHITE,'bold':True},'row_height':30,'vertical_alignment':'center'}
def widths(s,vals,nrows):
 for i,w in enumerate(vals):s.get_range_by_indexes(0,i,nrows,1).format.column_width=w
 s.freeze_panes.freeze_rows(5)
monthly=wb.worksheets.add('Monthly Performance')
title(monthly,'MONTHLY PERFORMANCE',subtitle='Historical purchase cohorts, 2016–2018 | Olist dataset | Rates are Excel formulas')
monthly.get_range('A5:I5').values=[['Purchase month','Orders','Order value + freight (R$)','Eligible deliveries','Late deliveries','Late rate','Canceled','Cancel rate','Mean review']]
header(monthly,9)
mr=sorted(d['monthly'],key=lambda x:x['month']);start=6;end=start+len(mr)-1
rows=[[x['month'],x['orders'],x['gmv_brl'],x['eligible_deliveries'],x['late'],None,x['cancelled'],None,x['mean_review']] for x in mr]
monthly.get_range_by_indexes(5,0,len(rows),9).values=rows
for i in range(start,end+1):
 monthly.get_range(f'F{i}').formulas=[[f'=IFERROR(E{i}/D{i},0)']]
 monthly.get_range(f'H{i}').formulas=[[f'=IFERROR(G{i}/B{i},0)']]
monthly.get_range(f'F{start}:F{end}').set_number_format('0.0%')
monthly.get_range(f'H{start}:H{end}').set_number_format('0.0%')
monthly.get_range(f'C{start}:C{end}').set_number_format('#,##0.00')
monthly.get_range(f'B{start}:E{end}').format.row_height=22
monthly.get_range(f'I{start}:I{end}').set_number_format('0.00')
widths(monthly,[19,14,25,20,20,16,15,16,16],max(end+2,40))
try:
 c=monthly.charts.add('line',monthly.get_range(f'A5:B{end}'))
 c.title_text='Order volume by purchase month';c.set_position('K5','T19')
except Exception as e:print('Monthly chart skipped:',str(e)[:100])
regional=wb.worksheets.add('Regional RCA')
title(regional,'DESTINATION REGION RCA',subtitle='State-level impact and rate: prioritize both affected volume and relative risk')
regional.get_range('A5:I5').values=[['State','Orders','Eligible deliveries','Late deliveries','Late rate','Canceled','Cancel rate','Order value (R$)','Mean review']]
header(regional,9)
sr=sorted(d['states'],key=lambda x:-x['late']);sr_end=5+len(sr)
regional.get_range_by_indexes(5,0,len(sr),9).values=[[x['state'],x['orders'],x['eligible_deliveries'],x['late'],None,x['cancelled'],None,x['gmv_brl'],x['mean_review']] for x in sr]
for i in range(6,sr_end+1):
 regional.get_range(f'E{i}').formulas=[[f'=IFERROR(D{i}/C{i},0)']]
 regional.get_range(f'G{i}').formulas=[[f'=IFERROR(F{i}/B{i},0)']]
regional.get_range(f'E6:E{sr_end}').set_number_format('0.0%')
regional.get_range(f'G6:G{sr_end}').set_number_format('0.0%')
regional.get_range(f'H6:H{sr_end}').set_number_format('#,##0.00')
widths(regional,[14,15,21,18,16,14,17,23,17],max(sr_end+2,38))
try:
 c=regional.charts.add('bar',regional.get_range(f'A5:D{min(sr_end,17)}'))
 c.title_text='Late deliveries - top regions';c.set_position('K5','T19')
except Exception as e:print('Regional chart skipped:',str(e)[:100])
case=wb.worksheets.add('March 2018 RCA')
inv=d['investigation'];cohort=inv['cohort'];pr=inv['prior_month'];nx=inv['next_month']
title(case,'MARCH 2018 | DELIVERY RCA',subtitle='Descriptive investigation. Purchase cohorts, not dates of delivery; does not prove causality')
case.get_range('A5:E5').values=[['Cohort','Eligible','Late count','Late rate','Mean review']]
header(case,5)
case.get_range('A6:E8').values=[[x['month'],x['eligible_deliveries'],x['late'],None,x['mean_review']] for x in (pr,cohort,nx)]
for i in range(6,9):case.get_range(f'D{i}').formulas=[[f'=IFERROR(C{i}/B{i},0)']]
case.get_range('D6:D8').set_number_format('0.0%')
case.get_range('A11:H11').values=[['State','March orders','Eligible deliveries','Late orders','Late rate','Share of March late','Historical late rate','Rate gap (pp)']]
case.get_range('A11:H11').format={'fill':TEAL,'font':{'color':WHITE,'bold':True},'row_height':30}
top=inv['top_states_by_late_count'];case.get_range_by_indexes(11,0,len(top),8).values=[[x['state'],x['orders'],x['eligible_deliveries'],x['late'],None,None,next((s['late_rate_pct']/100 for s in sr if s['state']==x['state']),0),None] for x in top]
for i in range(12,12+len(top)):
 case.get_range(f'E{i}').formulas=[[f'=IFERROR(D{i}/C{i},0)']]
 case.get_range(f'F{i}').formulas=[[f'=IFERROR(D{i}/$C$7,0)']]
 case.get_range(f'H{i}').formulas=[[f'=(E{i}-G{i})*100']]
case.get_range(f'E12:G{11+len(top)}').set_number_format('0.0%')
case.get_range(f'H12:H{11+len(top)}').set_number_format('0.0')
case.merge_cells('A23:H23');case.get_range('A23').values=[['NEXT STEPS — investigate seller routes, freight, item mix and promised ETAs before attributing causes']]
case.get_range('A23:H23').format={'fill':PALE,'font':{'color':TEAL,'bold':True},'row_height':28}
widths(case,[18,20,20,16,18,20,22,20],34)
overview=wb.worksheets.add('Executive Overview')
title(overview,'RETAILPULSE | ANALYST SCORECARD',subtitle='Olist historical marketplace data | 99,441 unique orders | Dec 2026 analysis')
score=[['Metric','Value','Interpretation'],
 ['Orders',None,'Unique valid orders across observed purchase dates'],
 ['Order value + freight (BRL)',None,'Gross order value proxy, not realized revenue'],
 ['Cancellation rate',None,'Canceled / all valid orders'],
 ['Late-delivery rate',None,'Late / delivered with estimated delivery timestamp'],
 ['Reviewed orders',d['overall']['reviewed'],'Orders with valid review score'],
 ['Source period',f"{d['period']['first']} to {d['period']['last']}",'2016–2018 historical; latest months can be incomplete']]
overview.get_range('A5:C11').values=score;header(overview,3)
overview.get_range('B6').formulas=[[f"=SUM('Monthly Performance'!B{start}:B{end})"]]
overview.get_range('B7').formulas=[[f"=SUM('Monthly Performance'!C{start}:C{end})"]]
overview.get_range('B8').formulas=[[f"=IFERROR(SUM('Monthly Performance'!G{start}:G{end})/SUM('Monthly Performance'!B{start}:B{end}),0)"]]
overview.get_range('B9').formulas=[[f"=IFERROR(SUM('Monthly Performance'!E{start}:E{end})/SUM('Monthly Performance'!D{start}:D{end}),0)"]]
overview.get_range('B8:B9').set_number_format('0.00%');overview.get_range('B7').set_number_format('#,##0.00')
overview.merge_cells('A14:C14');overview.get_range('A14').values=[['EXECUTIVE FINDINGS']]
overview.get_range('A14:C14').format={'fill':NAVY,'font':{'color':WHITE,'bold':True},'row_height':26}
findings=[
 f"March 2018 purchase cohort: {cohort['late']:,} late / {cohort['eligible_deliveries']:,} delivered = {cohort['late_rate_pct']:.2f}% late.",
 f"February 2018: {pr['late_rate_pct']:.2f}% late; April 2018: {nx['late_rate_pct']:.2f}% late. Comparative, not causal.",
 f"Top regions March: {', '.join(x['state']+' '+str(x['late']) for x in top[:3])} late deliveries.",
 'Follow-up: segment seller/customer state, freight, order mix and ETA patterns. Validate sample sizes.',
 'Data lineage: Olist Brazilian E-Commerce Public Dataset via Kaggle. No customer-identifying data in this report.']
for i,t in enumerate(findings,16):overview.merge_cells(f'A{i}:C{i}');overview.get_range(f'A{i}').values=[[t]];overview.get_range(f'A{i}:C{i}').format.row_height=27
widths(overview,[37,30,100],29)
defs=wb.worksheets.add('Metric Dictionary')
title(defs,'METRICS & DATA LINEAGE',end='C',subtitle='Use these definitions consistently when presenting findings')
defs.get_range('A5:C5').values=[['Metric','Definition and denominator','Source or caveat']];header(defs,3)
rr=[
 ['Orders','Count distinct valid order_id','olist_orders_dataset.csv'],
 ['Order value + freight','Sum of order line-item price + freight (BRL)','olist_order_items_dataset.csv; NOT recognized revenue'],
 ['Late deliveries','Delivered after estimated customer delivery date','olist_orders_dataset.csv'],
 ['Late rate','Late deliveries / delivered orders with a valid ETA','Only delivered and ETA-eligible'],
 ['Cancellation rate','Status canceled / all valid orders','Orders without customer delivery excluded from late denominator'],
 ['Review score','Mean of valid per-order review scores','Multiple review rows collapsed to order level'],
 ['Month','Purchase timestamp truncated to month','Not delivery calendar month'],
 ['Region','Customer state','olist_customers_dataset.csv'],
 ['Investigation','High delay cohort with >= 500 eligible deliveries','Descriptive statistical selection; no causal claim'],
 ['Dataset URL','https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce','Olist original public Kaggle dataset'],
 ['Created','2026-12-01','Project created using historically collected records']]
defs.get_range_by_indexes(5,0,len(rr),3).values=rr
widths(defs,[25,75,78],20)
path=R/'RetailPulse_Olist_Excel_Report.xlsx';SpreadsheetFile.export_xlsx(wb).save(str(path));print('EXPORTED',path)
try:
 print('CHECK',wb.inspect({'kind':'table','range':'Executive Overview!A5:C10','include':'values,formulas','table_max_rows':6,'table_max_cols':3}).ndjson[:1600])
except Exception as exc:print('Inspect warning',exc)
