import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import shutil
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT/'chapter-09'
TEMPLATES = ROOT/'workflow-templates'
FILES = sorted(TEMPLATES.glob('09-*.json'))


class WorkflowTests(unittest.TestCase):
    def test_structure(self):
        self.assertEqual(len(FILES),4)
        for file in FILES:
            doc = json.loads(file.read_text())
            self.assertFalse(doc['active'])
            names = {node['name'] for node in doc['nodes']}
            self.assertEqual(len(names),len(doc['nodes']))
            for node in doc['nodes']:
                self.assertNotIn('credentials',node)
                self.assertIn(node['type'].split('.')[-1],('code','manualTrigger','scheduleTrigger'))
            for start,link in doc['connections'].items():
                self.assertIn(start,names)
                self.assertIn(link['main'][0][0]['node'],names)
            self.assertEqual('Daily at 17 local' in names,file.stem=='09-report')

    def test_rebuild(self):
        with TemporaryDirectory() as temp:
            dest = Path(temp)
            (dest/'chapter-09').mkdir()
            (dest/'workflow-templates').mkdir()
            script = dest/'chapter-09/build_workflows.py'
            shutil.copyfile(LAB/'build_workflows.py',script)
            subprocess.run([sys.executable,str(script)],check=True)
            for f in FILES:
                rebuilt = dest/'workflow-templates'/f.name
                self.assertEqual(json.loads(f.read_text()),json.loads(rebuilt.read_text()))

    @unittest.skipUnless(shutil.which('node'), 'Requires Node.js')
    def test_samples(self):
        subprocess.run(['node', LAB/'check-workflows.js'],check=True,timeout=15)
