"""کنترل تشخیص تغییر و حذف در مسیرهای بوتکمپ."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from care import platform_delta,digest,fingerprint
from standard import protect

class PlatformTests(unittest.TestCase):
    def test_change_and_deletion(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            p=root/'main.ts'
            p.write_bytes(b'old')
            base={p.name:digest(b'old')}
            self.assertEqual(platform_delta([p],base,root),([],[]))
            p.write_bytes(b'new')
            self.assertEqual(platform_delta([p],base,root),([p],[]))
            self.assertEqual(platform_delta([],{'missing.sql':'old'},root),([],['missing.sql']))

    def test_new_and_protected(self):
        for name in ('frontends/a.css','databases/a.sql','scripts/a.mjs','packages/a.json'):
            self.assertEqual(platform_delta([Path(name)],{},Path('.')),([Path(name)],[]))
            with self.assertRaises(ValueError):
                protect(['tools/care.py',name],set())

    def test_workspace(self):
        files=fingerprint()
        for name in ('tools/is-base.json','package.json','docs/residence-is.md','RULE.md'):
            self.assertIn(name,files)
