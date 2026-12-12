import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / (name + '.py'))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def synthetic_bundle(path, tamper=False):
    verifier = module('verify_evidence')
    output = io.StringIO()
    fields = ['FileName','H1_Finite','Volume_Calls','Total_s','Volume_s',
              'QRS_minus_R','QRS_First_s','Eligible_Cycles']
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for index in range(2):
        writer.writerow(dict(zip(fields, [f'synthetic_{index}',10,2,1,.8,0,.1,30])))
    data = {verifier.MASTER: b'synthetic master', verifier.AUDIT: b'synthetic audit',
            verifier.RECORDS: output.getvalue().encode(),
            verifier.INTEGRITY: json.dumps({'records_tda_success':2,'h1_finite_total':20,'volume_calls':4}).encode()}
    data[verifier.SUMS] = ''.join(f'{hashlib.sha256(v).hexdigest()}  {k}\n' for k,v in data.items()).encode()
    if tamper:
        data[verifier.RECORDS] += b'\n'
    with zipfile.ZipFile(path, 'w') as archive:
        for name, content in data.items():
            archive.writestr(name, content)


class EvidenceChecks(unittest.TestCase):
    def test_synthetic_evidence_and_claim_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'synthetic.zip'
            synthetic_bundle(path)
            result = module('verify_evidence').verify(path)
            self.assertEqual((result['records'],result['h1_finite'],result['volume_calls']), (2,20,4))
            self.assertFalse(result['original_artifact_independently_verified'])
            self.assertNotIn('synthetic_0', json.dumps(result))

    def test_tampered_evidence_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'synthetic.zip'
            synthetic_bundle(path, tamper=True)
            with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
                module('verify_evidence').verify(path)

    def test_ecg_archive_integrity_claim_is_not_promoted_without_receipt(self):
        cohort = json.loads((ROOT / 'evidence/COHORT_QC_AGGREGATE.json').read_text())
        sources = json.loads((ROOT / 'evidence/SOURCES.json').read_text())
        archive = next(item for item in sources['sources'] if item.get('id') == 'ECGData.zip')
        self.assertEqual(cohort['archive_integrity'], 'official_size_and_md5_match')
        self.assertEqual(
            cohort['archive_integrity_reconciliation']['status'],
            'historical_claim_not_independently_reproducible',
        )
        self.assertFalse(archive['full_file_downloaded'])
        self.assertFalse(archive['full_file_md5_verified'])
        self.assertEqual(sources['integrity_reconciliation']['status'], 'conflicting_unverified')

    def test_complete_model_grid(self):
        grid = json.loads((ROOT / 'configs/model_grid.json').read_text())
        candidates = sum(m['candidate_count'] for m in grid['models'].values()) * len(grid['N_values']) * len(grid['tasks'])
        self.assertEqual(candidates, 4446)
        self.assertEqual(candidates * grid['folds'], grid['expected_fold_evaluations'])


class NotebookChecks(unittest.TestCase):
    def inspect_cells(self, cells):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'test.ipynb'
            path.write_text(json.dumps({'nbformat':4,'cells':cells}))
            return module('inspect_notebook').inspect(path)

    def test_compile_error_is_reported(self):
        report = self.inspect_cells([{'cell_type':'code','source':'def broken(:\n'}])
        self.assertEqual(report['compile_errors'][0]['cell'], 1)

    def test_magic_is_not_silently_certified(self):
        report = self.inspect_cells([{'cell_type':'code','source':'!pip install dependency\n'}])
        self.assertEqual(report['ipython_transform_required'], [1])
        self.assertEqual(report['scope'], 'static_heuristics_only_no_scientific_validation')

    def test_embedded_source_is_not_executed(self):
        report = self.inspect_cells([{'cell_type':'code','source':'raise RuntimeError("must not execute")\n'}])
        self.assertEqual(report['compile_errors'], [])


if __name__ == '__main__':
    unittest.main()
