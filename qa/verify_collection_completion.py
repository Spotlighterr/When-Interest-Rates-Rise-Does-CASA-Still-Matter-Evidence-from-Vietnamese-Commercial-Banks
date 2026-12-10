"""Check actual collected data, immutable sources and known correction cases."""
from pathlib import Path
from decimal import Decimal
import csv, hashlib, json, unittest

ROOT=Path(__file__).resolve().parents[1]
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class CollectionChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out=max(ROOT.glob('outputs/vendor_intake/*/collection_summary.json'),key=lambda p:p.stat().st_mtime).parent
        cls.rows=read(cls.out/'collected_21_bank_panel_v1.csv')
        cls.by={(r['bank'],r['period']):r for r in cls.rows}
        cls.manual=read(ROOT/'data/processed/balance_completion_20261207_v1.csv')+read(ROOT/'data/processed/public_scale_outlier_review_20261207_v1.csv')
    def test_sample_unique_and_no_agribank(self):
        self.assertEqual(len(self.rows),504);self.assertEqual(len(self.by),504)
        self.assertEqual(len({r['bank'] for r in self.rows}),21)
        self.assertNotIn('AGRB',{r['bank'] for r in self.rows})
    def test_observed_balance_coverage_and_sanity(self):
        for r in self.rows:
            assets=Decimal(r['total_assets_mn'] or r['secondary_total_assets_mn'])
            self.assertGreater(assets,0)
            for v in ('customer_deposits_mn','gross_loans_mn','interbank_deposits_mn'):
                self.assertTrue(r[v] or r['secondary_'+v],(r['bank'],r['period'],v))
                value=Decimal(r[v] or r['secondary_'+v]);self.assertGreater(value,0)
                self.assertLessEqual(value,assets,(r['bank'],r['period'],v))
    def test_manual_units_and_source_hashes(self):
        self.assertEqual(len(self.manual),57)
        for r in self.manual:
            self.assertEqual(sha(ROOT/f'data/raw/reports/{r["source_id"]}.pdf'),r['report_sha256'])
            self.assertEqual(sha(ROOT/r['image_path']),r['image_sha256'])
            value=Decimal(r['raw_value'].replace(',',''))
            if r['unit']=='VND':value/=1000000
            self.assertEqual(value,Decimal(r['value_vnd_mn']))
    def test_known_transcription_and_scope_corrections(self):
        self.assertEqual(float(self.by['ACB','2023Q3']['customer_deposits_mn']),445499845)
        row=self.by['MSB','2024Q1']
        self.assertEqual(float(row['total_assets_mn']),278789550)
        self.assertEqual(row['deposit_expense_quarter_mn'],'')
        for bank,period,var in [('LPB','2024Q2','gross_loans_mn'),('TPB','2019Q1','interbank_deposits_mn')]:
            self.assertIn('SCOPE_EQUIVALENCE_PENDING',self.by[bank,period][var+'_quality'])
        self.assertFalse((ROOT/'data/processed/ABB_full_quantity_2024Q2_pilot_values_v1.csv').exists())
    def test_mbb_explicit_component_sums(self):
        for r in self.manual:
            if r.get('observed_components'):
                self.assertEqual(sum(map(int,r['observed_components'].split('+'))),int(r['raw_value'].replace(',','')))
    def test_abb_fourth_quarter_uses_annual_less_nine_months(self):
        flow=next(r for r in read(ROOT/'data/processed/public_gap_verified_flows_20261207_v2.csv') if r['bank']=='ABB' and r['period']=='2022Q4')
        annual=next(r for r in read(ROOT/'data/processed/ABB_gap_review_2022Q4_pilot_values_v1.csv') if r['variable']=='deposit_expense_annual_mn')
        nine=next(r for r in read(ROOT/'data/processed/ABB_gap_review_2022Q3_pilot_values_v1.csv') if r['variable']=='deposit_expense_ytd_mn')
        self.assertEqual(int(flow['value_vnd_mn']),int(annual['value_vnd_mn'])-int(nine['value_vnd_mn']))
        self.assertEqual(flow['expense_scope'],'unknown')
        self.assertEqual(float(self.by['ABB','2022Q4']['deposit_expense_quarter_mn']),1288797)
    def test_vendor_originals_unchanged(self):
        for r in read(ROOT/'outputs/vendor_intake/20261207T081524074007Z/file_inventory.csv'):
            self.assertEqual(sha(ROOT/'fiinpro'/r['file']),r['sha256'])
            self.assertEqual(sha(ROOT/r['original_copy']),r['sha256'])
    def test_aggregator_bad_values_quarantined(self):
        rejected=read(self.out/'secondary_value_quarantine.csv')
        self.assertGreaterEqual(len(rejected),1)
        self.assertTrue(any(r['bank']=='BID' and r['period']=='2019Q1' for r in rejected))
        for r in self.rows:
            for k,v in r.items():
                if k.startswith('secondary_') and k.endswith('_mn') and v:
                    primary=r[k[len('secondary_'):]]
                    if primary:self.assertLessEqual(abs(Decimal(v)-Decimal(primary)),2)
    def test_abb_broad_quantity_components(self):
        rows=read(ROOT/'data/processed/ABB_broad_quantity_panel_2020_2024_v1.csv')
        self.assertEqual(len(rows),20)
        self.assertEqual(sum(r['period'].startswith('2020') for r in rows),4)
        for r in rows:
            self.assertAlmostEqual(float(r['broad_casa_ratio']),float(r['broad_nonterm_deposits_mn'])/float(r['customer_deposits_mn']),places=12)
if __name__=='__main__':unittest.main(verbosity=2)
