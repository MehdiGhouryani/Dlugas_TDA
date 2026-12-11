"""Behavior checks on notebook cells; no ECG or medical annotations are included."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
HAS_DEPS = all(importlib.util.find_spec(name) is not None for name in ('numpy', 'pandas'))


@unittest.skipUnless(HAS_DEPS, 'notebook numerical dependencies are not installed')
class NotebookCore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        nb = json.loads((ROOT / 'notebooks/DLUGAS_UNIFIED.ipynb').read_text())
        cls.scope = {}
        for cell in nb['cells']:
            if cell['cell_type'] == 'code':
                source = ''.join(cell['source'])
                # Execute function definitions, not the run entrypoint.
                source = source.replace('\nmain(CONFIG)\n', '\n')
                exec(compile(source, '<notebook-cell>', 'exec'), cls.scope)

    def test_preprocessing_time_and_order(self):
        np = self.scope['np']
        signal = np.linspace(0, 1, 5000)
        cloud, baseline = self.scope['preprocess_ecg'](signal)
        self.assertEqual(cloud.shape, (10000, 2))
        self.assertAlmostEqual(cloud[0, 0], .001)
        self.assertAlmostEqual(cloud[-1, 0], 10.)
        self.assertEqual(cloud[0, 1], baseline)
        self.assertEqual(cloud[1, 1], signal[0])
        self.assertEqual(cloud[-1, 1], signal[-1])

    def test_no_silent_repair_for_invalid_values(self):
        shannon = self.scope['shannon']
        self.assertEqual(shannon([1, 0])[1], 'ok')
        self.assertEqual(shannon([1, -1])[1], 'negative_component')
        self.assertEqual(shannon([0, 0])[1], 'nonpositive_sum')
        with self.assertRaises(self.scope['InputError']):
            self.scope['validate_markers']([1, 1], 'QRS')

    def test_feature_schema_and_insufficient_cycle_policy(self):
        cycles = [{'p': .2+i*.001, 'birth': .1, 'death': .3+i*.001, 'T': 1.,
                   'A': .2, 'x': .1, 'y': -.2, 'index': i} for i in range(5)]
        result = {'cycles': cycles, 'persistence_all': [.2, .3], 'finite_h1_count': 2}
        feature_row = self.scope['feature_row']
        ready = feature_row(result, 5, [.5, 1.5, 2.5], 'raw_centroid_TA')
        self.assertEqual(ready['status'], 'ok')
        self.assertEqual(len(ready['features']), 38)
        self.assertEqual(feature_row(result, 6, [.5, 1.5], 'raw_centroid_TA')['status'], 'insufficient_cycles')
        self.assertEqual(feature_row(result, 5, [.5, 1.5], 'effective_xy')['status'], 'cycle_entropy_negative_component')

    def test_top_n_stops_only_after_all_cutoff_ties(self):
        import sys
        import types
        from unittest.mock import patch
        np = self.scope['np']
        called = []
        class Volume:
            def __init__(self, i): self.i = i
            def boundary_points(self):
                amp = .8 if self.i == 0 else .1
                return [[.4, amp], [.6, amp]]
        class Pair:
            def __init__(self, i): self.i = i
            def optimal_volume(self, **kwargs):
                called.append(self.i)
                return Volume(self.i)
        class Diagram:
            births = np.array([0., 0., 0., 0.])
            deaths = np.array([.9, .8, .8, .7])
            def pair(self, i): return Pair(i)
        class FakePDList:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def dth_diagram(self, degree): return Diagram()
            @staticmethod
            def from_alpha_filtration(*args, **kwargs): return FakePDList()
        hc = types.ModuleType('homcloud.interface')
        hc.PDList = FakePDList
        package = types.ModuleType('homcloud')
        package.interface = hc
        with patch.dict(sys.modules, {'homcloud': package, 'homcloud.interface': hc}):
            out = self.scope['extract_cycle_candidates'](np.ones((3, 2)), 0., [1., 3.], 2)
        self.assertEqual(called, [0, 1, 2])
        self.assertEqual([c['index'] for c in out['cycles']], [1, 2])
        self.assertFalse(out['all_candidates_examined'])

    def test_classification_does_not_silently_skip_when_requested(self):
        config = dict(self.scope['CONFIG'], run_classification=True)
        with self.assertRaises(NotImplementedError):
            self.scope['main'](config)


if __name__ == '__main__':
    unittest.main()
