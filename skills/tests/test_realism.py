"""Synthetic records for preflight ONLY; these are not simulation results."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

HUB = Path(__file__).resolve().parents[1] / 'nl2hardware-builder'
sys.path.insert(0, str(HUB / 'scripts'))
import realism
import task


class Realism(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / 'reports').mkdir()
        self.task = dict(mcu=dict(level='target', target='fixture', driver_scope='solver'))
        self.data = realism.template()
        self.data.update(controller='arm-bare-metal', simulation='forward', target='fixture',
                         elf='test.elf', bom='bom.json', cad='log', views='log', assembly='log',
                         build='log', boot='log')
        elf = b'\x7fELF\x01\x01' + bytes(10) + b'\x02\x00\x28\x00' + bytes(32)
        (self.root / 'test.elf').write_bytes(elf)
        (self.root / 'log').write_text('synthetic fixture')
        self.save('bom.json', [dict(id=i, driven=i == 'blade') for i in ('rail', 'motor', 'blade')])
        self.data['models'] = [dict(id=i, source='CAD', ports='test', model='log', validation='log')
                               for i in ('rail', 'motor', 'blade')]
        self.data['mechanisms'] = [dict(id='blade', support=['rail', 'blade'],
                                        drive=['motor', 'blade'], joints='log')]
        for kind in (*realism.TRIALS, 'transmission'):
            trial = dict(change=kind, quantity='x', unit='mm', tolerance=0.1)
            self.data['traces'][kind] = trial
            for key, value in [('baseline', 1), ('intervention', 0), ('restored', 1)]:
                trial[key] = kind + key + '.json'
                self.save(trial[key], dict(elf_sha256=hashlib.sha256(elf).hexdigest(), raw='log',
                                           quantity='x', unit='mm', value=value,
                                           time_s=dict(zip(realism.STEPS, range(7)))))

    def save(self, path, obj):
        task.save(self.root / path, obj)

    def check(self):
        self.save('reports/realism-product.json', self.data)
        return '\n'.join(realism.check(self.root, self.task, 'product', task.read))

    def test_complete_records_only_reach_review(self):
        self.assertEqual(self.check(), '')
        for role in ('reference', 'alternative'):
            self.assertTrue(realism.check(self.root, self.task, role, task.read))

    def test_host_replay_and_missing_arm(self):
        for level in ('na', 'host', 'partial', 'unknown'):
            self.task['mcu']['level'] = level
            self.assertIn('bare-metal', self.check())
        self.task['mcu']['level'] = 'target'
        self.data.update(controller='python', simulation='replay', elf='log')
        issues = self.check()
        for text in ('controller', 'forward', 'ARM executable', 'image mismatch'):
            self.assertIn(text, issues)

    def test_floating_part_missing_model_and_views(self):
        self.data['models'].pop()
        self.data['mechanisms'][0].update(support=['blade'], drive=['ghost', 'blade'])
        self.data['views'] = '../outside'
        issues = self.check()
        for text in ('support', 'drive path', 'BOM/model', 'views'):
            self.assertIn(text, issues)
        self.data['mechanisms'] = []
        self.assertIn('lacks mechanism', self.check())

    def test_missing_or_ineffective_perturbation(self):
        self.data['traces'].pop('transmission')
        self.data['traces']['drive']['tolerance'] = 1
        self.data['traces']['sensor']['intervention'] = 'driveintervention.json'
        issues = self.check()
        for text in ('transmission', 'no measured intervention effect', 'reused intervention'):
            self.assertIn(text, issues)

    def test_invalid_time_and_recovery(self):
        path = 'sensorrestored.json'
        run = task.read(self.root / path)
        run['time_s']['read'] = 10
        run['value'] = 0
        self.save(path, run)
        self.assertIn('unordered', self.check())
        self.assertIn('recovery out of tolerance', self.check())

    def test_photo_sources_and_offline_rights(self):
        record = dict(mode="B", photos=[])
        data = dict(appearance=record)
        self.assertTrue(task.appearance_issues(self.root, data))
        photo = dict(kind="generated", model="fixture", source="https://example.org/test",
                     locator="page 1", verification="test fixture", rights="link_only")
        record["photos"].append(photo)
        self.assertTrue(task.appearance_issues(self.root, data))
        photo["kind"] = "product_photo"
        self.assertFalse(task.appearance_issues(self.root, data))
        self.assertTrue(task.appearance_issues(self.root, data, offline=True))
        photo.update(file="public/test.jpg", rights="redistributable", license="test-index")
        (self.root / "public").mkdir()
        (self.root / photo["file"]).write_bytes(b"synthetic index test; not an image")
        self.assertFalse(task.appearance_issues(self.root, data, offline=True))
        photo["source"] = "local.png"
        self.assertTrue(task.appearance_issues(self.root, data))
        record["mode"] = "A"
        self.assertTrue(task.appearance_issues(self.root, data))
        record["photos"] = []
        self.assertFalse(task.appearance_issues(self.root, data))

    def test_plan_and_skills_agree(self):
        for node in json.loads((HUB / 'references/flow.json').read_text('utf8'))['stages']:
            if node['id'] not in ('research', 'standards'):
                self.assertIn(node['r1'], (HUB.parent / node['skill'] / 'SKILL.md').read_text('utf8'))


if __name__ == '__main__':
    unittest.main()
