"""آزمون ابزار نگهداری. ورودی نمونه‌های ساختگی و فایل‌های محلی، خروجی گزارش unittest. هیچ تغییری در مخزن نمی‌دهد."""
import unittest, standard
from care import graph, diff, extract, build, ROOT, db_result, digest

class Checks(unittest.TestCase):
    def test_incoming_and_outgoing(self):
        tables, edges = graph("CREATE TABLE a(id int); CREATE TABLE b(id int REFERENCES a(id)); ALTER TABLE a ADD FOREIGN KEY(id) REFERENCES b(id);")
        self.assertEqual(tables, {'a','b'})
        self.assertEqual(edges, {('a','b'), ('b','a')})

    def test_broken_target(self):
        with self.assertRaises(ValueError):
            graph("CREATE TABLE child (k int REFERENCES absent(id));")

    def test_stale(self):
        self.assertEqual(set(diff({'x':'old','gone':'a'}, {'x':'new','y':'b'})), {'x','y','gone'})
        self.assertEqual(digest(b'a\r\n'),digest(b'a\n'))

    def test_fake_pass(self):
        self.assertFalse(db_result(0,'ERROR: duplicate booking\ntest_result = "PASS"'))
        self.assertFalse(db_result(1,'test_result = "PASS"'))
        self.assertFalse(db_result(0,'PASS'))
        self.assertTrue(db_result(0,'test_result = "PASS"'))

    def test_real_sources(self):
        forms=extract(standard.CLIENT/'Accommodation_Technical_Design_FA.docx')
        self.assertIn('صف پذیرش',str(forms['03']))
        pages=build()
        self.assertIn('benefit_split',pages['04'])
        self.assertIn('allocation',pages['04'])
        self.assertIn('08A',pages)
        self.assertNotIn('benefit_split',pages['03'])

if __name__ == '__main__':
    unittest.main()
