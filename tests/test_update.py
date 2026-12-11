import contextlib
import csv
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('updater', ROOT / 'scripts/update.py')
updater = importlib.util.module_from_spec(spec)
spec.loader.exec_module(updater)


class UpdateTests(unittest.TestCase):
    def inputs(self):
        # Retain offline inputs for review; never contact the public website.
        directory = Path(tempfile.mkdtemp(prefix='gh329-dataset-'))
        for name, (collection, _) in updater.FEEDS.items():
            value = {collection: []}
            if name == 'parameter-changes':
                row = dict.fromkeys(updater.FEEDS[name][1].split())
                row.update(id='pc-'+'a'*64, trade_date='2026-10-13', previous_date='2026-10-12', exchange='SHFE', product='CU', contract='CU2610', field='margin_spec', unit='decimal_ratio', old=.1, new=.2, old_value='', new_value='', source_url='https://www.shfe.com.cn/', notice_url='')
                value.update(format='cec-parameter-changes/v1', builtAt='2026-12-11T00:00:00Z', coverage={'from':'2026-10-13','through':'2026-10-13','exchanges':['SHFE']}, license='https://creativecommons.org/licenses/by/4.0/', changes=[row])
            (directory / (name+'.json')).write_text(json.dumps(value), encoding='utf-8')
        return directory

    def outputs(self, directory):
        with contextlib.redirect_stdout(io.StringIO()):
            return updater.build_outputs(directory)

    def test_feed_fixed_columns_and_stable_bytes(self):
        directory = self.inputs()
        a, b = self.outputs(directory), self.outputs(directory)
        self.assertEqual(a, b)
        self.assertEqual(len(a), 10)
        rows = list(csv.DictReader(io.StringIO(a['parameter-changes.csv'].decode())))
        self.assertEqual(list(rows[0]), updater.FEEDS['parameter-changes'][1].split())
        self.assertEqual(rows[0]['old'], '0.1')
        self.assertIsInstance(json.loads(a['parameter-changes.json'])['changes'][0]['new'], float)
        self.assertIn('coverage', json.loads(a['parameter-changes.json']))

    def test_whole_snapshots_still_blocked(self):
        for key in ('products', 'currentParameters', 'current_parameters'):
            with self.subTest(key=key):
                with self.assertRaisesRegex(ValueError, 'parameter table key'):
                    updater.assert_no_parameter_table('history', {'changes':[{'detail':{key:[]}}]})
        updater.assert_no_parameter_table('allowed-history', {'parameters':{'changes':[{'field':'margin_spec','old':.1,'new':.2}]}})

    def test_snapshot_rejected_before_any_output(self):
        directory = self.inputs()
        path = directory / 'parameter-changes.json'
        value = json.loads(path.read_text())
        value['currentParameters'] = []
        path.write_text(json.dumps(value))
        with self.assertRaisesRegex(ValueError, 'parameter table key'):
            self.outputs(directory)

    def test_fixed_history_columns_reject_schema_drift(self):
        directory = self.inputs()
        path = directory / 'parameter-changes.json'
        value = json.loads(path.read_text())
        value['changes'][0]['surprise'] = 1
        path.write_text(json.dumps(value))
        with self.assertRaisesRegex(ValueError, 'fixed v1 columns'):
            self.outputs(directory)

    def test_object_detail_csv_and_null(self):
        cols = updater.FEEDS['parameter-changes'][1]
        row = dict.fromkeys(cols.split())
        row.update(detail={'old':{'client_limit':100},'new':{'client_limit':50}})
        encoded = updater.csv_bytes([row], cols, fixed=True)
        result = list(csv.DictReader(io.StringIO(encoded.decode())))[0]
        self.assertEqual(json.loads(result['detail'])['old']['client_limit'],100)
        self.assertEqual(result['new'],'')


if __name__ == '__main__':
    unittest.main()
