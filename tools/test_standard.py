"""آزمون قواعد توسعه با تغییر عمدی نمونه‌ها در حافظه. مخزن و تنظیمات گیت تغییر نمی‌کنند."""
import unittest, standard
from copy import deepcopy
from datetime import date
import care
from standard import validate_review, size_check, protect, pr_check, source_id
from registry import compare, catalogue

class Governance(unittest.TestCase):
    def setUp(self):
        self.sources={'tools/care.py':'123'}
        self.review=dict(id='REV-002', at='2026-12-19T10:00:00+03:30', reviewer='agent-local',
            scope='control',record='CHG-002',evidence='RUN-002',fingerprint=source_id(self.sources),
            reason='کنترل جدید برای شناسایی ناسازگاری پیوندها', findings='تغییر در خروجی کنترل بررسی شد و قواعد محصول بدون تغییر باقی ماند',
            risk='اجرای از راه دور هنوز بررسی نشده است')
    def test_review_bound_to_input(self):
        validate_review(self.review,self.sources)
        with self.assertRaises(ValueError):
            validate_review(self.review,{'tools/care.py':'new'})
    def test_empty_or_wrong_review(self):
        for key,value in [('reason',' ' * 60),('findings','ok'),('record','RUN-001'),('evidence','')]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_review(dict(self.review,**{key:value}),self.sources)
    def test_control_and_product(self):
        protect(['src/price.py','tests/test_new.py'],set())
        for control in ['tools/care.py','.github/workflows/test.yml','tests/test_price.py','tools/test_care.py']:
            with self.assertRaises(ValueError):
                protect(['src/price.py',control],{control})
    def test_limit_with_expiry(self):
        size_check({'a.py':400},{},date.today())
        with self.assertRaises(ValueError):
            size_check({'a.py':401},{},date.today())
        with self.assertRaises(ValueError):
            size_check({'a.py':401},{'a.py':dict(until='2020-01-01',limit=405,reason='test',owner='x',record='GAP-001')},date.today())
    def test_missing_trailer(self):
        with self.assertRaises(ValueError):
            pr_check(['src/booking.py'],set(),'fix without context','')
    def test_bidirectional(self):
        x=catalogue()
        self.assertEqual(len(x['features']),25)
        for group in ['features','processes']:
            y=deepcopy(x)
            y[group].pop()
            with self.assertRaises(ValueError):
                compare(x,y)
            with self.assertRaises(ValueError):
                compare(y,x)
    def test_wrong_table_link(self):
        x=catalogue()
        y=deepcopy(x)
        y['processes'][0]['tables'][0]='ghost'
        with self.assertRaises(ValueError):
            compare(y,x)
    def test_change_needs_real_trailer(self):
        body='Scope: control\nWhy: protect inputs\nEvidence: unit tests\nDocs: updated\nRisk: not deployed'
        files=['tools/care.py',standard.PREFIX+'records/CHG-001.md']
        with self.assertRaises(ValueError):
            pr_check(files,set(),'not a trailer',body)
        pr_check(files,set(),'Record: CHG-001',body)
        with self.assertRaises(ValueError):
            pr_check(files,{standard.PREFIX+'records/CHG-001.md'},'Record: CHG-001',body)

    def test_no_control_in_product_change(self):
        for path in ['tests/price.test.ts','apps/x/tests/test_old.py','tools/standard.py','.agents/skills/residence-care/SKILL.md']:
            with self.assertRaises(ValueError):
                protect(['apps/x/pay.ts',path],{path})

    def test_explicit_exception(self):
        exception=dict(until='2027-01-01',limit=430,reason='وقت محدود برای جداسازی قرارداد عمومی',owner='maintainer',record='GAP-001')
        size_check({'a.py':410},{'a.py':exception},date(2026,12,19))
        with self.assertRaises(ValueError):
            size_check({'a.py':431},{'a.py':exception},date(2026,12,19))

if __name__=='__main__':
    unittest.main()
