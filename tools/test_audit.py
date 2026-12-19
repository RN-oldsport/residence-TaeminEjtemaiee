"""کنترل نمونه‌های نامعتبر با داده ساختگی و بدون تغییر فایل اصلی."""
import unittest
from pathlib import Path
import standard as s
import care

class Audit(unittest.TestCase):
    def setUp(self):
        self.body='Scope: maintenance\nWhy: documentation update\nEvidence: unit tests\nDocs: updated\nRisk: not deployed'
    def test_locations(self):
        self.assertTrue((s.DOC/'registry/ids.json').is_file())
        self.assertEqual(care.DOC,s.DOC)
    def test_mixed(self):
        for file in ['schema.sql','src/testimonials.py','services/pay.js','src/pay.py']:
            with self.subTest(file=file),self.assertRaises(ValueError):
                s.protect([file,'tools/care.py'],{'tools/care.py'})
    def test_existing_test(self):
        with self.assertRaises(ValueError):
            s.protect(['src/pay.py','src/pay_test.py'],{'src/pay_test.py'})
    def test_duplicate_scope(self):
        with self.assertRaises(ValueError):
            s.pr_check(['README.md'],set(),'',self.body+'\nScope: control')
    def test_protected_scope(self):
        with self.assertRaises(ValueError):
            s.pr_check(['tools/care.py'],set(),'',self.body)
    def test_maintenance(self):
        s.pr_check(['README.md'],set(),'',self.body.replace('\n','\r\n'))
    def test_old_log(self):
        path=(s.DOC/'records/RUN-001.md').relative_to(s.ROOT).as_posix()
        with self.assertRaises(ValueError):
            s.pr_check([path],{path},'',self.body)
    def test_false_success(self):
        for line in ['test_result = "PASS"\nERROR : error','test_result = "PASS"\ntest_result = "FAIL"']:
            self.assertFalse(care.db_result(0,line))

    def test_application_scope(self):
        with self.assertRaises(ValueError):
            s.pr_check(['src/booking.py'],set(),'',self.body)

    def test_evidence_header_and_version(self):
        from unittest.mock import patch
        import json
        sources={'code':'a'}
        real=s.text
        def fake(path):
            if path.name=='REV-002.json':
                return json.dumps(dict(json.loads(real(path)),fingerprint=s.source_id(sources)))
            if path.name=='RUN-002.md':
                return '# RUN-002 · result\n\nevidence | 2026-01-01T10:00:00+00:00 | '+state+'\n\nFingerprint: '+version+'\nevidence | unrelated | pass\n'+'evidence text '*14
            return real(path)
        with patch.object(s,'text',fake):
            for state,version in [('fail',s.source_id(sources)),('pass','0'*64)]:
                with self.subTest(state=state),self.assertRaises(ValueError):
                    s.review_file('REV-002',sources)
            state,version='pass',s.source_id(sources)
            self.assertTrue(s.review_file('REV-002',sources))
    def test_owner_approval(self):
        index=s.indexes()[s.DOC/'records/DEC/INDEX.md']
        for key in ['DEC-001','DEC-002','DEC-003']:
            row=next(x for x in index.splitlines() if '['+key+' ' in x)
            self.assertIn('approved-by-owner',row)
        self.assertNotIn('proposed',index)

    def test_changed_decision_loses_approval(self):
        from unittest.mock import patch
        original=s.text
        def changed(path):
            return original(path)+('changed' if path.name=='DEC-002.md' else '')
        with patch.object(s,'text',changed),self.assertRaises(ValueError):
            s.indexes()
