import csv,tempfile,pathlib,unittest,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
from build import aggregate
class TestAnalytics(unittest.TestCase):
 def test_real_logic_with_minimal_fixture(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d);raw=p/'raw';raw.mkdir()
   files={
    'olist_orders_dataset.csv':(['order_id','customer_id','order_purchase_timestamp','order_delivered_customer_date','order_estimated_delivery_date','order_status'],[['1','c','2018-01-01 00:00:00','2018-01-06 00:00:00','2018-01-05 00:00:00','delivered'],['2','c','2018-01-07 00:00:00','','2018-01-09 00:00:00','canceled']]),
    'olist_order_items_dataset.csv':(['order_id','price','freight_value'],[['1','100','10'],['1','50','5'],['2','80','8']]),
    'olist_customers_dataset.csv':(['customer_id','customer_state','customer_city'],[['c','SP','Sao Paulo']]),
    'olist_order_reviews_dataset.csv':(['order_id','review_score'],[['1','2']])}
   for name,(header,rows) in files.items():
    with (raw/name).open('w',newline='') as f:
     w=csv.writer(f);w.writerow(header);w.writerows(rows)
   out=aggregate(raw,p/'web');self.assertEqual(out['overall']['orders'],2);self.assertEqual(out['overall']['gmv_brl'],253);self.assertEqual(out['overall']['late_rate_pct'],100);self.assertEqual(out['overall']['cancel_rate_pct'],50)
   self.assertEqual(out['quality']['reviewed_orders'],1)
if __name__=='__main__':unittest.main()
