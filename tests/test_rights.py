from pathlib import Path
import unittest,json,sys,hashlib,tempfile,html
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'adapter')]
import rights,build,html_notice

class Rights(unittest.TestCase):
    def test_source(self):
        self.assertEqual(build.REPO,'https://github.com/cheercheung/nano-banana-3-skills-for-production.git')
        self.assertEqual(len(build.manifest()),51)
        for file in ['LICENSE','NOTICE']:
            data=(ROOT/'licenses'/('cheercheung.'+file)).read_bytes()
            self.assertEqual(build.digest(data),build.manifest()[file])
    def test_units(self):
        self.assertEqual(set(build.NAMES),{'direct-web-avatar','direct-product-images','direct-motion-poster','direct-parallax','direct-relighting'})
        self.assertEqual(set(build.NAMES),{p.name for p in (ROOT/'skills').iterdir() if p.is_dir()})
    def test_map_contract(self):
        p=json.loads((ROOT/'adapter/lighting.json').read_text())
        self.assertEqual(set(p),{'off','albedo','normal','roughness','depth'})
        self.assertIn('fixture A',p['off'].format(what='fixture A'))
        self.assertEqual(len(set(p.values())),5)
    def test_incomplete_template(self):
        with self.assertRaises(ValueError):
            rights.adapt('relight_build.py','',build.replace_once,build.replace_block)
    def test_mit_links(self):
        for filename in ('render_parallax.py','build_poster.py'):
            sample='import json\nMIT, see ../LICENSE\nf.write(html_out)'
            text=rights.adapt(filename,sample,build.replace_once,build.replace_block)
            self.assertIn('../licenses/25d-poster/LICENSE',text)
        self.assertIn('Permission is hereby granted',(ROOT/'licenses/25d-poster/LICENSE').read_text())
    def test_safe_embedding(self):
        with tempfile.TemporaryDirectory() as d:
            unit=Path(d)
            (unit/'licenses').mkdir()
            for name in ('LICENSE','NOTICE','licenses/cheercheung.NOTICE'):
                (unit/name).write_text('</pre><script>test</script>')
            fragment=rights.fragment(unit)
            self.assertNotIn('<script>',fragment)
            self.assertIn('direct-licenses:target',fragment)
    def test_partial_document(self):
        from unittest.mock import patch
        with patch.object(Path,'read_text',return_value='<aside id="direct-licenses"></aside>'):
            with self.assertRaises(ValueError): html_notice.with_notices('truncated')
            self.assertIn('</aside></body>',html_notice.with_notices('<html><body></body></html>'))
