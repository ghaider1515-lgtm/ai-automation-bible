from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

LAB = Path(__file__).resolve().parents[1] / 'chapter-06'
JSC = Path('/System/Library/Frameworks/JavaScriptCore.framework/Versions/A/Helpers/jsc')
ENGINE = shutil.which('node') or shutil.which('jsc') or (str(JSC) if JSC.exists() else None)


class DeskTests(unittest.TestCase):
    def test_assets(self):
        html = (LAB/'desk.html').read_text(encoding='utf-8')
        for name in ('desk.js','controls.js'):
            self.assertIn(f'src="{name}"',html)
            self.assertTrue((LAB/name).is_file())
        self.assertNotIn('https://',html)

    @unittest.skipUnless(ENGINE, 'JavaScriptCore or Node required')
    def test_workflow_and_mock_page(self):
        names = ['desk','check','mock-page','controls','check-page']
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'verify.js'
            path.write_text('\n'.join((LAB/(s+'.js')).read_text(encoding='utf-8')
                                      for s in names), encoding='utf-8')
            subprocess.run([ENGINE,str(path)],check=True,timeout=15)
