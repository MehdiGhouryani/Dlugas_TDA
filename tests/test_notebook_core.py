"""Behavior checks on notebook cells; no ECG or medical annotations are included."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
HAS_DEPS = all(importlib.util.find_spec(name) is not None for name in ('numpy', 'pandas'))


@unittest.skipUnless(HAS_DEPS, 'notebook numerical dependencies are not installed')
class NotebookCore(unittest.TestCase):
    def test_onset_benchmark_matches_notebook_on_ties_and_empty_inputs(self):
        from research.probe_qtdb_replay import errors_ms
        compare = self.scope['compare_fiducial_series']
        for ref, pred, expected in [
            ([1.], [1.05], [50.]), ([1.], [1.05001], []),
            ([1., 1.06], [.95, 1.02], [-50., -40.]),
            ([], [], []), ([], [1.], []), ([1.], [], []),
            ([1., 1.03], [1.02], [-10.])
        ]:
            self.assertEqual(errors_ms(ref, pred, 50), expected)
            report = compare(ref, pred, 50)
            self.assertEqual(report['tp'], len(expected))
            self.assertEqual(report['_timing_errors_seconds'], [e/1000 for e in expected])

    def test_maximum_cardinality_beats_cheaper_partial_matching(self):
        import numpy as np
        ref = np.arange(100)*.05
        pred = ref+.05
        result = self.scope['compare_fiducial_series'](ref, pred, 50)
        self.assertEqual(result['tp'], 100)
        self.assertAlmostEqual(result['timing_mae_seconds'], .05)

    def test_sparse_qtdb_failure_preserves_reference_denominator(self):
        from research.probe_qtdb_replay import summarize
        record = [(3, 'ValueError', {'DWT_500': {50: []}}),
                  (3, None, {'DWT_500': {50: [-10., 20., 30.]}})]
        result = summarize([record, []])
        self.assertEqual(result['records_with_windows'], 1)
        self.assertEqual(result['DWT_failed_windows'], {'ValueError': 1})
        self.assertEqual(result['modes_by_tolerance_ms']['DWT_500']['50']['fraction'], .5)

    def test_equal_counts_do_not_allow_two_peaks_in_one_interval(self):
        with self.assertRaisesRegex(self.scope['InputError'], 'exactly one'):
            self.scope['validate_record_fiducials']([.1, .7], [.2, .4])

    def test_official_pilot_requires_full_raw_parity(self):
        check = self.scope['pilot_is_complete']
        cv = dict(fold_checks=390, predictions=780)
        raw = dict(valid=260, values=26130, mismatched=0)
        report = dict(agreement_on_available_rows=True, selected_cbc=300,
                      modes={'raw_centroid_TA': raw})
        self.assertTrue(check(cv, report))
        self.assertFalse(check(cv, dict(report, selected_cbc=299)))
        self.assertFalse(check(cv, dict(report, agreement_on_available_rows=False)))
        self.assertFalse(check(dict(cv, predictions=779), report))
        for key in raw:
            raw[key] += 1
            self.assertFalse(check(cv, report))
            raw[key] -= 1

    def test_random_marker_screen_accounts_for_all_draws(self):
        from contextlib import nullcontext
        from unittest.mock import patch
        import numpy as np
        rows = [dict(status='ok', zip_member=i, raw_rhythm='AFIB' if i%2 else 'SR')
                for i in range(100)]
        rows.append(dict(status='missing_file'))
        def detect(i):
            if i < 20:
                raise self.scope['InputError']('misaligned')
            return np.array([.1, .6]), np.array([.2, .7]), int(i < 40)
        screen = self.scope['screen_marker_coverage']
        with patch.object(self.scope['zipfile'], 'ZipFile', return_value=nullcontext()), patch.dict(
                self.scope, exploratory_markers=detect, load_lead_ii=lambda path, **kw: kw['zip_member']):
            result = screen(rows, 'archive')
            self.assertEqual(result['counts'], dict(aligned=60, incomplete=20, alignment_rejected=20))
            self.assertEqual(result['by_rhythm']['AFIB']['aligned'], 30)
            self.assertEqual(screen(rows, 'archive', 25), screen(rows, 'archive', 25))
            for size in (True, 0, 101):
                with self.assertRaises(self.scope['InputError']):
                    screen(rows, 'archive', size)
            with self.assertRaises(self.scope['InputError']):
                screen(rows[:50], 'archive')

    def test_direct_comparison_requires_unique_paired_signals(self):
        import numpy as np
        signal = np.arange(5000, dtype=float)
        for signals, markers in (([], []), ([signal], []), ([signal]*2, [None]*2),
                                 ([signal]*11, [None]*11)):
            with self.assertRaises(self.scope['InputError']):
                self.scope['compare_backend_signals'](signals, markers, 'unused', {})

    def test_automatic_pilot_separates_custom_and_full_runs(self):
        from unittest.mock import patch
        config = dict(self.scope['CONFIG'], profile='PILOT_10')
        with patch.dict(self.scope, run_official_pilot=lambda cfg: 'pilot'):
            self.assertEqual(self.scope['main'](config), 'pilot')
            for option in ('run_full_classification', 'run_tda', 'run_cohort_audit'):
                with self.assertRaises(self.scope['InputError']):
                    self.scope['main'](dict(config, **{option: True}))

    def test_pilot_screening_counts_exclusions_and_never_fills_missing_markers(self):
        from unittest.mock import patch
        from contextlib import nullcontext
        import numpy as np
        rows = [dict(record_id=f'{code}-{i}', raw_rhythm=code, zip_member=i, status='ok')
                for code in ('AFIB', 'SR') for i in range(8)]
        def detect(index):
            if index == 0:
                raise self.scope['InputError']('alignment rejected')
            return np.array([.4, .8]), np.array([.5, .9]), int(index == 1)
        with patch.object(self.scope['zipfile'], 'ZipFile', return_value=nullcontext()), patch.dict(
            self.scope, exploratory_markers=detect, load_lead_ii=lambda path, **kw: kw['zip_member']
        ):
            select = self.scope['select_pilot_markers']
            markers, counts = select({'records': rows}, 'archive')
            self.assertEqual(len(markers), 10)
            for group in ('AFIB', 'SR'):
                self.assertEqual(counts[group], dict(screened=7, alignment_rejected=1,
                                                     incomplete=1, selected=5))
                self.assertNotIn(group+'-1', markers)
                self.assertNotIn(group+'-7', markers)
            with self.assertRaises(self.scope['InputError']):
                select({'records': rows[:8]}, 'archive')

    def test_incomplete_pilot_matrices_are_never_scored(self):
        result = self.scope['pilot_cv_checks']('missing', {n: {'model_ready':9} for n in range(5,31)})
        self.assertEqual(result['fold_checks'], 0)
        self.assertEqual(result['unavailable_N'], list(range(5,31)))

    def test_paired_oof_labels_are_matched_by_id_and_fold(self):
        compare = self.scope['paired_oof_counts']
        a = [dict(record_id=str(i), fold=i//2, y_true=i%2, y_pred=i%2) for i in range(10)]
        b = [dict(x) for x in reversed(a)]
        b[0]['y_pred'] = 0
        a[0]['y_pred'] = 1
        self.assertEqual(compare(a,b), dict(both_correct=8, both_wrong=0,
                                          strict_correct_only=1, initial_correct_only=1))
        with self.assertRaises(self.scope['InputError']):
            compare(a, b[:-1]+[b[0]])
        b[0]['fold'] = 0
        with self.assertRaises(self.scope['InputError']):
            compare(a, b)

    def test_filter_pairing_distinguishes_exclusions_from_changed_predictors(self):
        compare = self.scope['filter_feature_grid']
        rows = [dict(id=i, T=.1, A=.2 if i else .6, p=.5) for i in range(6)]
        matrices = {}
        grid = compare(rows[::-1], .5, [.2, .7], [.3, .8], [.1]*6, [.6]*6, [.5]*6, matrices)
        self.assertEqual(set(matrices), {5})
        self.assertEqual([len(x) for x in matrices[5]], [38, 38])
        self.assertNotEqual(*matrices[5])
        self.assertEqual(grid['5']['shared_cycles'], 4)
        self.assertEqual(grid['5']['changed_selection'], 1)
        self.assertEqual(grid['5']['changed_rows'], 1)
        self.assertEqual(grid['5']['compared_values'], 38)
        self.assertEqual(grid['6']['initial_only'], 1)
        self.assertEqual(grid['6']['compared_values'], 0)
        self.assertEqual(grid['7']['neither'], 1)
        rows[0]['T'] = .7
        same = compare(rows, .5, [.2, .7], [.3, .8], [.1]*6, [.6]*6, [.5]*6)
        self.assertEqual(same['5']['changed_selection'], 0)
        self.assertEqual(same['5']['changed_values'], 0)
        self.assertEqual(same['6']['neither'], 1)
        coverage = self.scope['stress_filter_counts'](rows, .5, .7)[1]
        item = dict(coverage=coverage, pairs=same, rhythm='SA')
        summarize = self.scope['summarize_filter_pairs']
        report = summarize([item]*10)
        self.assertEqual(report['by_raw_rhythm']['SA']['6']['strict_excluded'], 10)
        coverage['5']['strict'] = 0
        with self.assertRaises(self.scope['InputError']):
            summarize([item]*10)

    def test_stress_thresholds_and_time_cut_after_rescue(self):
        count = self.scope['stress_filter_counts']
        rows = [dict(A=.5, T=.1)]*5
        total, grid = count(rows, 0., .2)
        self.assertEqual(total, 5)
        self.assertEqual(grid['5'], dict(strict=1, initial=0, adaptive=1, relaxed=1))
        self.assertEqual(grid['6']['adaptive'], 0)
        rows = [dict(A=.2, T=.2)]*5 + [dict(A=.9, T=.1)]*5
        total, grid = count(rows, .5, .2)
        self.assertEqual(total, 0)
        self.assertEqual(grid['5'], dict(strict=0, initial=0, adaptive=0, relaxed=0))
        self.assertEqual(grid['10']['relaxed'], 1)

    def test_stress_does_not_fill_short_records(self):
        count = self.scope['stress_filter_counts']
        import numpy as np
        total, grid = count([dict(A=.1, T=.1)]*9, .5, np.float64(.2))
        json.dumps([total, grid])
        self.assertEqual(len(grid), 26)
        self.assertEqual(grid['9']['strict'], 1)
        self.assertEqual(grid['10']['strict'], 0)
        with self.assertRaises(self.scope['InputError']):
            self.scope['summarize_stress']([], 61)

    def test_ordered_backend_requires_complete_boundary_and_feature_agreement(self):
        import copy
        summarize = self.scope['summarize_ordered_backend']
        raw = dict(valid=26, values=2613, invalid={}, mismatched=0, max_abs_delta=0.)
        other = dict(raw, valid=0, values=0, invalid={'cycle_entropy_negative_component': 26})
        row = dict(selected=30, seconds=dict(tree=.1, cbc=3.), boundary_mismatches=0,
                   max_cycle_delta=0., modes=dict(raw_centroid_TA=raw, effective_xy=other))
        rows = [copy.deepcopy(row) for _ in range(10)]
        self.assertTrue(summarize(rows)['selected_parity'])
        prefix = self.scope['ordered_backend_summary']
        others = [dict(unselected=2, boundary_mismatches=0, displacements=0) for _ in rows]
        self.assertTrue(prefix(rows, others)['prefix_parity'])
        self.assertEqual(prefix(rows, others)['examined'], 320)
        others[0]['displacements'] = 1
        self.assertFalse(prefix(rows, others)['prefix_parity'])
        with self.assertRaises(self.scope['InputError']):
            prefix(rows, others[:-1])
        with self.assertRaises(self.scope['InputError']):
            summarize(rows[:-1])
        rows[0]['boundary_mismatches'] = 1
        self.assertFalse(summarize(rows)['selected_parity'])
        rows[0]['boundary_mismatches'] = 0
        rows[2]['modes']['raw_centroid_TA']['values'] -= 1
        self.assertFalse(summarize(rows)['selected_parity'])

    def test_geometry_probe_separates_global_and_rank_changes(self):
        import copy
        a = dict(cycles=[dict(T=.1, A=.3, x=.4, y=.1, birth=.2, death=.7, p=.5)
                         for _ in range(30)], finite_h1_count=30, persistence_all=[.5]*30)
        b = copy.deepcopy(a)
        b['cycles'][-1]['x'] += .01
        b['finite_h1_count'] += 1
        b['persistence_all'].append(.25)
        keys = ['count', 'selected', 'global_entropy', 'rhythm']
        stats = dict(records=0, h1_changed=0, h1_delta=[], rows=0, changed_rows=0,
                     max_abs=dict.fromkeys(keys, 0.), changed_by_group=dict.fromkeys(keys, 0))
        update = self.scope['update_geometry_deltas']
        update(stats, a, a, [.1, .8])
        self.assertEqual(stats['changed_rows'], 0)
        update(stats, a, b, [.1, .8])
        self.assertEqual(stats['changed_by_group'], dict(count=26, selected=1, global_entropy=26, rhythm=0))
        self.assertEqual(stats['h1_delta'], [0, 1])
        b['cycles'].pop()
        with self.assertRaises(self.scope['InputError']):
            update(stats, a, b, [.1, .8])

    def test_geometry_probe_enforces_pilot_limit(self):
        for size in (0, 9, 11):
            with self.assertRaises(self.scope['InputError']):
                self.scope['pilot_geometry_sensitivity']([None]*size, [None]*size, None)

    def test_onset_shift_uses_shared_pairs_and_strict_next_beat(self):
        from research.probe_onset_features import compare_cycles
        a = dict(cycles=[dict(index=1, T=.25, x=.5), dict(index=2, T=.1, x=.15)])
        b = dict(cycles=[dict(index=2, T=.1, x=.16), dict(index=1, T=.25, x=.01)])
        shifts, switches, same = compare_cycles(a, b, [.25, .75], [.26, .76])
        self.assertFalse(same)
        self.assertEqual(switches, 1)
        self.assertAlmostEqual(max(shifts), 490.)

    def test_backend_pilot_strict_selection_and_entropy(self):
        import copy
        row = dict(cycles=[dict(index=i, T=.1, A=.3, x=.4, y=.1, birth=.2,
                                death=.7, p=.5, boundary_point_count=4) for i in range(30)],
                   finite_h1_count=30, persistence_all=[.5]*30, candidates_examined=30)
        other = copy.deepcopy(row)
        compare = self.scope['compare_probe_features']
        same = compare(row, other, [.1, .8, 1.5])
        self.assertTrue(same['selected_ids_match'])
        self.assertEqual(same['modes']['effective_xy']['values'], 2613)
        other['cycles'][-1].update(index=50, y=-.1)
        diff = compare(row, other, [.1, .8, 1.5])
        self.assertFalse(diff['selected_ids_match'])
        self.assertEqual(diff['modes']['effective_xy']['mismatched'], 1)
        self.assertEqual(diff['modes']['raw_centroid_TA']['mismatched'], 1)
        invalid = compare(other, other, [.1, .8, 1.5])
        self.assertEqual(invalid['modes']['effective_xy']['invalid'],
                         {'cycle_entropy_negative_component': 1})

    def test_backend_pilot_input_guards(self):
        pilot = self.scope['run_backend_pilot']
        for paths in ([], 'a.csv', list(map(str, range(11))), ['a.csv', 'a.csv'], ['out']):
            with self.assertRaises(self.scope['InputError']):
                pilot(paths, 'cache', 'out')

    def test_pilot_marker_export_replay_and_id_validation(self):
        import tempfile
        import numpy as np
        from unittest.mock import patch
        rows = self.scope['pilot_marker_rows']
        markers = (np.array([.1, .8]), np.array([.15, .5, .85]), 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'markers.json'
            with patch.dict(self.scope, exploratory_markers=lambda _: markers):
                rows(['a.csv'], [None], export_path=path)
            self.assertEqual(json.loads(path.read_text())['records'][0]['missing_onsets'], 1)
            q, r, missing = rows(['a.csv'], [None], marker_path=path)[0]
            np.testing.assert_array_equal(q, markers[0])
            np.testing.assert_array_equal(r, markers[1])
            self.assertIsNone(missing)
            for names in (['b.csv'], ['a.csv', 'sub/a.csv']):
                with self.assertRaises(self.scope['InputError']):
                    rows(names, [None], marker_path=path)
            with self.assertRaises(self.scope['InputError']):
                rows(['a.csv'], [None], marker_path=path, export_path=path)

    @unittest.skipUnless(importlib.util.find_spec('homcloud'), 'HomCloud unavailable')
    def test_component_distances_match_homcloud(self):
        import homcloud.interface as hc
        import numpy as np
        a = np.array([[0., 1.], [0., 1.], [2., 4.], [4., 4.01]])
        b = np.array([[0., 1.], [0.1, 1.2], [2.1, 4.2]])
        diagrams = [hc.PD.from_birth_death(1, d[:, 0].copy(), d[:, 1].copy()) for d in (a, b)]
        expected = [hc.distance.bottleneck(*diagrams, delta=0.),
                    hc.distance.wasserstein(*diagrams, power=2, internal_p=float('inf'), delta=1e-6)]
        np.testing.assert_allclose(self.scope['exact_diagram_distances'](a, b), expected, rtol=1e-6)

    def test_diagram_distances_against_exhaustive_assignments(self):
        import itertools
        import numpy as np
        distance = self.scope['exact_diagram_distances']
        rng = np.random.default_rng(801)
        for m, n in itertools.product(range(4), repeat=2):
            for scale in (1., 1e-10):
                a, b = [np.sort(rng.integers(0, 6, (size, 2)), axis=1)*scale
                        for size in (m, n)]
                cost = np.zeros((m+n, m+n))
                cost[:m, :n] = np.max(abs(a[:, None] - b), axis=2)
                cost[:m, n:] = np.diff(a)/2
                cost[m:, :n] = np.diff(b).T/2
                options = [cost[np.arange(m+n), list(p)] for p in itertools.permutations(range(m+n))]
                expected = (min(x.max(initial=0) for x in options),
                            min(np.linalg.norm(x) for x in options))
                np.testing.assert_allclose(distance(a, b), expected, rtol=1e-12, atol=0)
        repeated = np.tile([[0., 1.]], (32, 1))
        self.assertEqual(distance(repeated, repeated), (0., 0.))
        for bad in ([[1., 0.]], [[0., np.inf]], [1., 2.]):
            with self.assertRaises(self.scope['InputError']):
                distance(bad, repeated)

    @classmethod
    def setUpClass(cls):
        nb = json.loads((ROOT / 'notebooks/DLUGAS_ECG_TDA_REPRODUCTION.ipynb').read_text())
        cls.scope = {}
        for cell in nb['cells']:
            if cell['cell_type'] == 'code':
                source = ''.join(cell['source'])
                # Execute function definitions, not the run entrypoint.
                source = source.replace('\nmain(CONFIG)\n', '\n')
                exec(compile(source, '<notebook-cell>', 'exec'), cls.scope)

    def test_environment_preflight_reports_versions_and_resources(self):
        report = self.scope['preflight_environment']()
        self.assertIn('numpy', report['packages'])
        self.assertIn('pandas', report['packages'])
        self.assertIn('python_version', report)
        self.assertIn('disk_free_gb', report)
        self.assertGreater(report['disk_free_gb'], 0)

    def test_environment_preflight_enforces_tda_dependency_pins(self):
        from unittest.mock import patch
        with patch.object(self.scope['importlib'].metadata, 'version', return_value='0'), \
             patch.dict(self.scope, {'_solver_fingerprint': lambda: 'test-solver'}):
            with self.assertRaisesRegex(self.scope['InputError'], 'Pinned dependency mismatch'):
                self.scope['preflight_environment'](require_tda=True, strict_dependency_pins=True)

    def test_data_intake_uses_verified_local_inputs(self):
        import tempfile
        from unittest.mock import patch
        calls = []
        def fake_audit(diagnostics, archive, output_dir, chunk_size=100):
            calls.append((diagnostics, archive, str(output_dir), chunk_size))
            return {
                'merged_audit_path': str(Path(output_dir) / 'cohort_audit.json'),
                'total_records': 10, 'scanned_records': 10, 'complete': True,
            }
        with tempfile.TemporaryDirectory() as tmp, \
             patch.dict(self.scope, {'run_cohort_audit': fake_audit}):
            config = {
                'download_official_inputs': False,
                'diagnostics_path': 'Diagnostics.xlsx',
                'ecg_archive_path': 'ECGData.zip',
                'audit_output_dir': tmp,
                'audit_chunk_size': 25,
            }
            result = self.scope['run_data_intake'](config)
            self.assertEqual(result['audit_path'], str(Path(tmp) / 'cohort_audit.json'))
            self.assertEqual(result['archive_path'], str(Path('ECGData.zip').resolve()))
            self.assertEqual(calls, [('Diagnostics.xlsx', 'ECGData.zip', tmp, 25)])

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

    def test_tda_execution_requires_explicit_scientific_gates(self):
        config = dict(self.scope['CONFIG'])
        with self.assertRaisesRegex(self.scope['InputError'], 'QRS-onset/R-wave detector'):
            self.scope['require_tda_research_gates'](config)
        config['allow_unvalidated_fiducials_for_research'] = True
        with self.assertRaisesRegex(self.scope['InputError'], 'General Position violation'):
            self.scope['require_tda_research_gates'](config)
        config['allow_general_position_violation_for_research'] = True
        self.scope['require_tda_research_gates'](config)
        config['run_mode'] = 'batch'
        config['record_limit'] = None
        with self.assertRaisesRegex(self.scope['InputError'], 'record_limit between 1 and 10'):
            self.scope['require_tda_research_gates'](config)
        config['record_limit'] = 10
        self.scope['require_tda_research_gates'](config)
    def test_general_position_diagnostic_reports_known_baseline_line(self):
        np = self.scope['np']
        cloud = np.column_stack((
            np.arange(8, dtype=float),
            np.array([.5, .1, .5, .2, .5, .3, .5, .4]),
        ))
        report = self.scope['general_position_diagnostic'](cloud, .5)
        self.assertEqual(report['status'], 'known_violation')
        self.assertEqual(report['baseline_line_points'], 4)
        self.assertEqual(report['baseline_line_collinear_triples_lower_bound'], 4)
        paper = self.scope['paper_grid_general_position_diagnostic'](5000)
        self.assertEqual(paper['baseline_line_points'], 5000)
        self.assertEqual(paper['baseline_line_collinear_triples_lower_bound'], 20820835000)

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

    def test_cache_reuse_invalidation_and_corruption(self):
        import hashlib
        import sys
        import tempfile
        import types
        from unittest.mock import patch
        np = self.scope['np']
        alpha_calls = []
        volume_calls = []
        class Volume:
            def __init__(self, i): self.i = i
            def boundary_points(self):
                amp = .8 if self.i == 0 else .1
                return [[.4, amp], [.6, amp]]
        class Pair:
            def __init__(self, i): self.i = i
            def optimal_volume(self, **kwargs):
                volume_calls.append(self.i)
                return Volume(self.i)
        class Diagram:
            births = np.array([0., 0., 0., 0.])
            deaths = np.array([.9, .8, .8, .7])
            def pair(self, i): return Pair(i)
        class FakePDList:
            def __init__(self, path=None): self.path = path
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def dth_diagram(self, degree): return Diagram()
            @staticmethod
            def from_alpha_filtration(*args, **kwargs):
                alpha_calls.append(1)
                Path(kwargs['save_to']).write_bytes(b'fake-pdgm')
                return FakePDList(kwargs['save_to'])
        hc = types.ModuleType('homcloud.interface')
        hc.PDList = FakePDList
        package = types.ModuleType('homcloud')
        package.interface = hc
        with tempfile.TemporaryDirectory() as tmp, \
             patch.dict(sys.modules, {'homcloud': package, 'homcloud.interface': hc}), \
             patch.dict(self.scope, {'_solver_fingerprint': lambda: 'test-solver'}), \
             patch.object(self.scope['importlib'].metadata, 'version', return_value='test'):
            raw = np.linspace(0, 1, 5000)
            first, status = self.scope['cached_tda'](raw, [.5, 1.5], 500, 2, tmp)
            self.assertEqual(status, 'computed')
            again, status = self.scope['cached_tda'](raw, [.5, 1.5], 500, 2, tmp)
            self.assertEqual(status, 'cache')
            self.assertEqual(first, again)
            changed_qrs, status = self.scope['cached_tda'](raw, [.5, 1.6], 500, 2, tmp)
            self.assertEqual(status, 'geometry_cache')
            self.assertEqual(len(alpha_calls), 1)
            self.assertEqual(len(volume_calls), 3)
            representative_files = list((Path(tmp) / 'representatives').glob('*.json'))
            self.assertEqual(len(representative_files), 3)
            self.assertEqual(changed_qrs['cycles'][0]['x'], 1.6 - .5)
            candidate_files = list((Path(tmp) / 'candidates').glob('*.json'))
            self.assertEqual(len(candidate_files), 2)
            geometry_files = list((Path(tmp) / 'geometry').glob('*.pdgm'))
            self.assertEqual(len(geometry_files), 1)
            # Corrupt a candidate payload: a matching signature must fail closed.
            for path in candidate_files:
                wrapper = json.loads(path.read_text())
                wrapper['payload']['finite_h1_count'] = 999
                path.write_text(json.dumps(wrapper))
            with self.assertRaisesRegex(ValueError, 'Invalid cache'):
                self.scope['cached_tda'](raw, [.5, 1.5], 500, 2, tmp)
            # The persistent geometry is separately integrity checked.
            geometry_files[0].write_bytes(b'corrupt')
            with self.assertRaisesRegex(ValueError, 'Invalid geometry cache'):
                self.scope['cached_geometry'](raw, 500, tmp)

    def test_legacy_tda_cache_is_reused_without_geometry_rebuild(self):
        import hashlib
        import tempfile
        from unittest.mock import patch
        np = self.scope['np']
        payload = {'cycles': [], 'persistence_all': [.1], 'finite_h1_count': 1,
                   'candidates_examined': 1, 'all_candidates_examined': True,
                   'conditional_top_n_certificate': True, 'elapsed_seconds': .01}
        with tempfile.TemporaryDirectory() as tmp, \
             patch.dict(self.scope, {'_solver_fingerprint': lambda: 'test-solver',
                                     'cached_geometry': lambda *a, **k: self.fail('legacy cache should bypass geometry')}), \
             patch.object(self.scope['importlib'].metadata, 'version', return_value='test'):
            raw = np.linspace(0, 1, 5000)
            signature = self.scope['tda_signature'](raw, [.5, 1.5], 500, 5)
            signature_hash = hashlib.sha256(self.scope['_canonical_json'](signature)).hexdigest()
            wrapper = {'signature': signature, 'payload': payload,
                       'payload_sha256': hashlib.sha256(self.scope['_canonical_json'](payload)).hexdigest()}
            (Path(tmp) / (signature_hash + '.json')).write_text(json.dumps(wrapper))
            result, source = self.scope['cached_tda'](raw, [.5, 1.5], 500, 5, tmp)
            self.assertEqual(source, 'cache')
            self.assertEqual(result, payload)

    def test_representative_cache_invalidates_when_solver_changes(self):
        import sys
        import tempfile
        import types
        from unittest.mock import patch
        np = self.scope['np']
        volume_calls = []
        alpha_calls = []
        class Volume:
            def __init__(self, index): self.index = index
            def boundary_points(self):
                amp = .8 if self.index == 0 else .1
                return [[.4, amp], [.6, amp]]
        class Pair:
            def __init__(self, index): self.index = index
            def optimal_volume(self, **kwargs):
                volume_calls.append(self.index)
                return Volume(self.index)
        class Diagram:
            births = np.array([0., 0., 0., 0.])
            deaths = np.array([.9, .8, .8, .7])
            def pair(self, index): return Pair(index)
        class FakePDList:
            def __init__(self, path=None): self.path = path
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def dth_diagram(self, degree): return Diagram()
            @staticmethod
            def from_alpha_filtration(*args, **kwargs):
                alpha_calls.append(1)
                Path(kwargs['save_to']).write_bytes(b'fake-pdgm')
                return FakePDList(kwargs['save_to'])
        hc = types.ModuleType('homcloud.interface')
        hc.PDList = FakePDList
        package = types.ModuleType('homcloud')
        package.interface = hc
        solver = {'sha': 'solver-a'}
        with tempfile.TemporaryDirectory() as tmp, \
             patch.dict(sys.modules, {'homcloud': package, 'homcloud.interface': hc}), \
             patch.dict(self.scope, {'_solver_fingerprint': lambda: solver['sha']}), \
             patch.object(self.scope['importlib'].metadata, 'version', return_value='test'):
            raw = np.linspace(0, 1, 5000)
            first, _ = self.scope['cached_tda'](raw, [.5, 1.5], 500, 2, tmp)
            self.assertEqual(len(volume_calls), 3)
            solver['sha'] = 'solver-b'
            second, source = self.scope['cached_tda'](raw, [.5, 1.5], 500, 2, tmp)
            self.assertEqual(source, 'geometry_cache')
            self.assertEqual(len(alpha_calls), 1)
            self.assertEqual(len(volume_calls), 6)
            self.assertEqual(len(list((Path(tmp) / 'geometry').glob('*.pdgm'))), 1)
            self.assertEqual(len(list((Path(tmp) / 'representatives').glob('*.json'))), 6)
            self.assertEqual(first['cycles'], second['cycles'])

    def test_structured_logger_and_run_ledger_resume(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            log_path = Path(tmp) / 'events.jsonl'
            config = {
                'run_id': 'unit-run',
                'run_state_dir': str(Path(tmp) / 'runs'),
                'log_path': str(log_path),
                'log_console': False,
                'entropy_mode': 'raw_centroid_TA',
                'qrs_onset_seconds': [.5, 1.5],
                'r_peak_seconds': [.6, 1.6],
            }
            self.scope['configure_logger'](config)
            first = self.scope['RunLedger'](config)
            first.stage('cohort_audit', 'COMPLETED', scanned=10)
            resumed = self.scope['RunLedger'](config)
            self.assertEqual(resumed.document['resume_count'], 1)
            self.assertEqual(resumed.document['stages']['cohort_audit']['status'], 'COMPLETED')
            self.scope['emit_log']('UNIT_TEST', metric=3)
            records = [json.loads(line) for line in log_path.read_text().splitlines()]
            self.assertEqual(records[-1]['event'], 'UNIT_TEST')
            self.assertEqual(records[-1]['run_id'], 'unit-run')
            self.assertNotIn('qrs_onset_seconds', log_path.read_text())
            with self.assertRaisesRegex(self.scope['InputError'], 'identity mismatch'):
                self.scope['RunLedger']({**config, 'entropy_mode': 'effective_xy'})
            self.scope['LOG_STATE'].update({'run_id': None, 'path': None, 'console': False})

    def test_cache_does_not_commit_failed_computation(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        np = self.scope['np']
        def fake_geometry(raw, fs, cache_dir, cloud=None, baseline=None, signature=None):
            path = Path(cache_dir) / 'fake.pdgm'
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'fake-pdgm')
            return path, baseline, signature, 'computed'
        def fail(*args): raise RuntimeError('injected failure')
        with tempfile.TemporaryDirectory() as tmp, \
             patch.dict(self.scope, {'cached_geometry': fake_geometry,
                                     'extract_cycle_candidates_from_pdgm': fail,
                                     '_solver_fingerprint': lambda: 'test-solver'}), \
             patch.object(self.scope['importlib'].metadata, 'version', return_value='test'):
            with self.assertRaisesRegex(RuntimeError, 'injected failure'):
                self.scope['cached_tda'](np.linspace(0, 1, 5000), [.5, 1.5], 500, 5, tmp)
            candidate_files = list((Path(tmp) / 'candidates').glob('*.json'))
            self.assertEqual(candidate_files, [])

    def test_chunk_resume_reuses_completed_record_and_writes_features(self):
        import hashlib
        import tempfile
        from unittest.mock import patch
        np = self.scope['np']
        pd = self.scope['pd']
        calls = []
        signature_calls = []
        original_signature = self.scope['tda_signature']
        cycles = [{'p': .2+i*.001, 'birth': .1, 'death': .3+i*.001, 'T': 1.,
                   'A': .2, 'x': .1, 'y': -.2, 'index': i} for i in range(5)]
        def fake_geometry(raw, fs, cache_dir, cloud=None, baseline=None, signature=None):
            path = Path(cache_dir) / 'fake.pdgm'
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'fake-pdgm')
            return path, baseline, signature, 'computed'
        def fake_tda(*args):
            calls.append(1)
            return {'cycles': cycles, 'persistence_all': [.2]*5, 'finite_h1_count': 5,
                    'candidates_examined': 5, 'all_candidates_examined': True,
                    'conditional_top_n_certificate': True, 'elapsed_seconds': .01,
                    'representative_cache_hits': 0, 'representative_cache_misses': 0}
        def counted_signature(*args):
            signature_calls.append(1)
            return original_signature(*args)
        with tempfile.TemporaryDirectory() as tmp, \
             patch.dict(self.scope, {'cached_geometry': fake_geometry,
                                     'extract_cycle_candidates_from_pdgm': fake_tda,
                                     'tda_signature': counted_signature,
                                     '_solver_fingerprint': lambda: 'test-solver'}), \
             patch.object(self.scope['importlib'].metadata, 'version', return_value='test'):
            tmp = Path(tmp)
            paths = [tmp/'one.csv', tmp/'two.csv']
            pd.DataFrame({'II': np.linspace(0, 1, 5000)}).to_csv(paths[0], index=False)
            pd.DataFrame({'II': np.linspace(1, 0, 5000)}).to_csv(paths[1], index=False)
            records = [{'record_id': str(i), 'raw_rhythm': 'SR', 'signal_path': str(p),
                        'zip_member': None, 'qrs_onset_seconds': [.5, 1.5],
                        'r_peak_seconds': [.6, 1.6]}
                       for i, p in enumerate(paths)]
            for row in records:
                _, _, row['fiducial_diagnostics'] = self.scope['validate_record_fiducials'](
                    row['qrs_onset_seconds'], row['r_peak_seconds'],
                )
            manifest_doc = {
                'schema': 3, 'records': records, 'audit_complete': True,
                'archive_fingerprint': {'status': 'verified', 'sha256': 'a' * 64},
                'audit_integrity_sha256': 'b' * 64, 'marker_file_sha256': 'c' * 64,
                'eligible_records': len(records), 'ready': len(records),
                'missing_marker_records': 0, 'extra_marker_records': 0,
                'fiducial_count_mismatch_records': 0,
                'first_qrs_near_start_records': 0,
                'marker_coverage': 1.0,
            }
            manifest_doc['manifest_sha256'] = hashlib.sha256(
                self.scope['_canonical_json'](manifest_doc)
            ).hexdigest()
            manifest = tmp/'manifest.json'; manifest.write_text(json.dumps(manifest_doc))
            config = dict(self.scope['CONFIG'], batch_manifest_path=str(manifest),
                          record_offset=0, record_limit=1, cycles_max=5, use_cache=True,
                          allow_unvalidated_fiducials_for_research=True,
                          allow_general_position_violation_for_research=True,
                          cache_dir=str(tmp/'cache'), features_dir=str(tmp/'features'),
                          batch_state_dir=str(tmp/'batch-state'))
            first = self.scope['run_batch'](config)
            self.assertEqual((first['selected'], first['completed'], first['cache_hits']), (1, 1, 0))
            self.assertEqual(first['status'], 'PARTIAL')
            self.assertFalse(first['cohort_complete'])
            # Process a disjoint second chunk; cohort completion aggregates both chunk receipts.
            config['record_offset'] = 1
            second_chunk = self.scope['run_batch'](config)
            self.assertEqual((second_chunk['selected'], second_chunk['completed'], second_chunk['failed']), (1, 1, 0))
            self.assertEqual(second_chunk['resumed_records'], 0)
            self.assertEqual(second_chunk['cohort_completed_records'], 2)
            self.assertEqual(second_chunk['cohort_remaining_records'], 0)
            self.assertEqual(second_chunk['status'], 'COMPLETED')
            self.assertTrue(second_chunk['cohort_complete'])
            self.assertEqual(len(calls), 2)
            self.assertEqual(len(signature_calls), 2)

            # Re-running a completed chunk reuses its feature artifact without loading ECG.
            config['record_offset'] = 0
            resumed = self.scope['run_batch'](config)
            self.assertEqual((resumed['completed'], resumed['failed'], resumed['cache_hits']), (1, 0, 0))
            self.assertEqual(resumed['resumed_records'], 1)
            self.assertEqual(resumed['feature_artifact_cache_hits'], 1)
            self.assertTrue(resumed['cohort_complete'])
            self.assertEqual(len(calls), 2)
            self.assertEqual(len(signature_calls), 2)

            # Cohort completion must notice corruption in a different, already completed chunk.
            second_hash = hashlib.sha256(b'1').hexdigest()
            second_state_path = (
                tmp/'batch-state'/resumed['run_identity_sha256']/'records'/(second_hash + '.json')
            )
            second_state = json.loads(second_state_path.read_text())
            (tmp/'features'/second_state['artifact_name']).write_text('{}')
            still_incomplete = self.scope['run_batch'](config)
            self.assertEqual(still_incomplete['resumed_records'], 1)
            self.assertFalse(still_incomplete['cohort_complete'])
            self.assertEqual(still_incomplete['cohort_remaining_records'], 1)
            self.assertEqual(still_incomplete['status'], 'PARTIAL')

            # The corrupted second chunk is regenerated from the TDA cache, then cohort completion returns.
            config['record_offset'] = 1
            repaired = self.scope['run_batch'](config)
            self.assertEqual((repaired['completed'], repaired['failed']), (1, 0))
            self.assertEqual(repaired['resumed_records'], 0)
            self.assertTrue(repaired['cohort_complete'])
            self.assertEqual(len(calls), 2)  # TDA geometry/candidate cache avoids recomputation.
            self.assertEqual(len(signature_calls), 3)  # Corrupt feature artifact is rebuilt from cached TDA.
            self.assertEqual(repaired['cache_hits'], 1)
            feature_files = list((tmp/'features').glob('*.json'))
            self.assertEqual(len(feature_files), 2)
            self.assertTrue(all(json.loads(f.read_text())['features_by_N']['5']['status'] == 'ok'
                                for f in feature_files))

    def test_batch_rejects_official_archive_changed_after_manifest_creation(self):
        import hashlib
        import tempfile
        import zipfile
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            archive = tmp / 'official.zip'
            with zipfile.ZipFile(archive, 'w') as zipped:
                zipped.writestr('record.csv', 'II\n' + '\n'.join(['0.1'] * 5000) + '\n')
            fingerprint = self.scope['fingerprint_file'](archive)
            receipt = self.scope['verify_file_fingerprint'](
                archive, fingerprint, fingerprint['bytes'], fingerprint['md5'],
            )
            row = {
                'record_id': 'archive-integrity', 'raw_rhythm': 'SR',
                'signal_path': str(archive), 'zip_member': 'record.csv',
                'qrs_onset_seconds': [.5, 1.5], 'r_peak_seconds': [.6, 1.6],
            }
            _, _, row['fiducial_diagnostics'] = self.scope['validate_record_fiducials'](
                row['qrs_onset_seconds'], row['r_peak_seconds'],
            )
            manifest = {
                'schema': 3, 'records': [row], 'audit_complete': True,
                'archive_fingerprint': receipt,
                'audit_integrity_sha256': 'b' * 64, 'marker_file_sha256': 'c' * 64,
                'eligible_records': 1, 'ready': 1, 'missing_marker_records': 0,
                'extra_marker_records': 0, 'fiducial_count_mismatch_records': 0,
                'first_qrs_near_start_records': 0, 'marker_coverage': 1.0,
            }
            manifest['manifest_sha256'] = hashlib.sha256(
                self.scope['_canonical_json'](manifest)
            ).hexdigest()
            manifest_path = tmp / 'manifest.json'
            manifest_path.write_text(json.dumps(manifest))
            with archive.open('ab') as stream:
                stream.write(b'changed')
            config = dict(
                self.scope['CONFIG'], batch_manifest_path=str(manifest_path),
                record_offset=0, record_limit=1, cycles_max=5,
                allow_unvalidated_fiducials_for_research=True,
                allow_general_position_violation_for_research=True,
                cache_dir=str(tmp / 'cache'), features_dir=str(tmp / 'features'),
                batch_state_dir=str(tmp / 'batch-state'),
            )
            with self.assertRaisesRegex(self.scope['InputError'], 'ECG archive changed'):
                self.scope['run_batch'](config)

    def test_batch_resume_rejects_tampered_record_receipt(self):
        import hashlib
        import tempfile
        from unittest.mock import patch
        np = self.scope['np']
        pd = self.scope['pd']
        cycles = [{'p': .2+i*.001, 'birth': .1, 'death': .3+i*.001, 'T': 1.,
                   'A': .2, 'x': .1, 'y': -.2, 'index': i} for i in range(5)]
        calls = []
        def fake_cached_tda(*args, **kwargs):
            calls.append(1)
            return (
                {'cycles': cycles, 'persistence_all': [.2]*5, 'finite_h1_count': 5,
                 'candidates_examined': 5},
                'computed',
                {
                    'geometry_cache_source': 'computed', 'cache_schema': 'split_v2',
                    'representative_cache_hits': 0, 'representative_cache_misses': 0,
                    'geometry_signature_sha256': 'd' * 64,
                    'candidate_signature_sha256': 'e' * 64,
                    'general_position_diagnostic': {
                        'status': 'known_violation', 'baseline_line_points': 5000,
                        'baseline_line_collinear_triples_lower_bound': 20820835000,
                    },
                },
            )
        with tempfile.TemporaryDirectory() as tmp, \
             patch.dict(self.scope, {
                 'cached_tda': fake_cached_tda,
                 '_solver_fingerprint': lambda: 'test-solver',
             }), \
             patch.object(self.scope['importlib'].metadata, 'version', return_value='test'):
            tmp = Path(tmp)
            signal = tmp / 'signal.csv'
            pd.DataFrame({'II': np.linspace(0, 1, 5000)}).to_csv(signal, index=False)
            row = {
                'record_id': 'tamper-test', 'raw_rhythm': 'SR',
                'signal_path': str(signal), 'zip_member': None,
                'qrs_onset_seconds': [.5, 1.5], 'r_peak_seconds': [.6, 1.6],
            }
            _, _, row['fiducial_diagnostics'] = self.scope['validate_record_fiducials'](
                row['qrs_onset_seconds'], row['r_peak_seconds'],
            )
            manifest = {
                'schema': 3, 'records': [row], 'audit_complete': True,
                'archive_fingerprint': {'status': 'verified', 'sha256': 'a' * 64},
                'audit_integrity_sha256': 'b' * 64, 'marker_file_sha256': 'c' * 64,
                'eligible_records': 1, 'ready': 1, 'missing_marker_records': 0,
                'extra_marker_records': 0, 'fiducial_count_mismatch_records': 0,
                'first_qrs_near_start_records': 0, 'marker_coverage': 1.0,
            }
            manifest['manifest_sha256'] = hashlib.sha256(
                self.scope['_canonical_json'](manifest)
            ).hexdigest()
            manifest_path = tmp / 'manifest.json'
            manifest_path.write_text(json.dumps(manifest))
            config = dict(
                self.scope['CONFIG'], batch_manifest_path=str(manifest_path),
                record_offset=0, record_limit=1, cycles_max=5,
                allow_unvalidated_fiducials_for_research=True,
                allow_general_position_violation_for_research=True,
                cache_dir=str(tmp / 'cache'), features_dir=str(tmp / 'features'),
                batch_state_dir=str(tmp / 'batch-state'),
            )
            first = self.scope['run_batch'](config)
            self.assertEqual(first['status'], 'COMPLETED')
            state_path = (
                tmp / 'batch-state' / first['run_identity_sha256'] / 'records'
                / (hashlib.sha256(b'tamper-test').hexdigest() + '.json')
            )
            state = json.loads(state_path.read_text())
            state['artifact_sha256'] = '0' * 64
            state_path.write_text(json.dumps(state))
            second = self.scope['run_batch'](config)
            self.assertEqual(second['completed'], 1)
            self.assertEqual(second['resumed_records'], 0)
            self.assertEqual(len(calls), 2)

    def test_archive_fingerprint_reuse_and_official_verification(self):
        import hashlib
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'archive.bin'
            payload = b'controlled test archive bytes'
            path.write_bytes(payload)
            from unittest.mock import patch
            import io
            original_open = io.open
            with patch('io.open', wraps=original_open) as open_file:
                fingerprint = self.scope['fingerprint_file'](path)
                repeated = self.scope['fingerprint_file'](path)
                self.assertEqual(open_file.call_count, 1)
            self.assertEqual(fingerprint, repeated)
            self.assertEqual(fingerprint['bytes'], len(payload))
            self.assertEqual(fingerprint['md5'], hashlib.md5(payload).hexdigest())
            self.assertEqual(fingerprint['sha256'], hashlib.sha256(payload).hexdigest())
            verified = self.scope['verify_official_ecg_archive'](
                path, fingerprint, expected_size=len(payload),
                expected_md5=hashlib.md5(payload).hexdigest())
            self.assertEqual(verified['status'], 'verified')
            other = Path(tmp) / 'other.bin'
            other.write_bytes(payload)
            with self.assertRaisesRegex(self.scope['InputError'], 'does not match this file'):
                self.scope['_validate_archive_fingerprint'](other, verified)
            path.write_bytes(payload + b'!')
            with self.assertRaisesRegex(self.scope['InputError'], 'does not match this file'):
                self.scope['_validate_archive_fingerprint'](path, verified)

    def test_figshare_download_and_resume_are_checksum_gated(self):
        import hashlib
        import tempfile
        from unittest.mock import patch

        class Response:
            def __init__(self, payload, status=200, headers=None):
                self.payload = payload
                self.status = status
                self.headers = headers or {}
            def getcode(self):
                return self.status
            def read(self, size=-1):
                if not self.payload:
                    return b''
                out, self.payload = self.payload[:size], self.payload[size:]
                return out
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False

        payload = b'figshare-resume-test-payload'
        digest = hashlib.md5(payload).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / 'Diagnostics.xlsx'
            with patch('urllib.request.urlopen', return_value=Response(payload)) as open_url:
                result = self.scope['download_figshare_file'](
                    123, destination, len(payload), digest, max_retries=1, timeout=1,
                    download_url='https://example.invalid/test')
            self.assertEqual(result['status'], 'verified')
            self.assertEqual(destination.read_bytes(), payload)
            self.assertEqual(open_url.call_count, 1)

            resumed_destination = Path(tmp) / 'ECGData.zip'
            partial = Path(str(resumed_destination) + '.part')
            split = 8
            partial.write_bytes(payload[:split])
            suffix = payload[split:]
            response = Response(
                suffix, status=206,
                headers={'Content-Range': f'bytes {split}-{len(payload)-1}/{len(payload)}'})
            def resume_url(request, timeout):
                self.assertEqual(request.get_header('Range'), f'bytes={split}-')
                return response
            with patch('urllib.request.urlopen', side_effect=resume_url):
                resumed = self.scope['download_figshare_file'](
                    456, resumed_destination, len(payload), digest, max_retries=1, timeout=1,
                    download_url='https://example.invalid/test')
            self.assertEqual(resumed['status'], 'verified')
            self.assertEqual(resumed_destination.read_bytes(), payload)
            self.assertFalse(partial.exists())

    def test_figshare_download_rejects_bad_checksum_without_promoting_file(self):
        import hashlib
        import tempfile
        from unittest.mock import patch

        class Response:
            status = 200
            headers = {}
            def __init__(self, payload):
                self.payload = payload
            def getcode(self):
                return self.status
            def read(self, size=-1):
                if not self.payload:
                    return b''
                out, self.payload = self.payload[:size], self.payload[size:]
                return out
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False

        payload = b'not-the-pinned-file'
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / 'ECGData.zip'
            with patch('urllib.request.urlopen', return_value=Response(payload)):
                with self.assertRaisesRegex(self.scope['InputError'], 'pinned official size and MD5'):
                    self.scope['download_figshare_file'](
                        456, destination, len(payload), hashlib.md5(b'expected').hexdigest(),
                        max_retries=1, timeout=1, download_url='https://example.invalid/test')
            self.assertFalse(destination.exists())
            self.assertTrue(Path(str(destination) + '.part').exists())

    def test_dataset_audit_chunks_and_marker_join(self):
        import tempfile
        import zipfile
        np = self.scope['np']
        pd = self.scope['pd']
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            diagnostics = tmp/'diagnostics.csv'
            pd.DataFrame({'FileName':['a','b','c','d'], 'Rhythm':['SR']*4}).to_csv(diagnostics, index=False)
            archive = tmp/'signals.zip'
            valid = 'II\n' + '\n'.join(str(x) for x in np.linspace(0, 1, 5000)) + '\n'
            constant = 'II\n' + '0\n'*5000
            with zipfile.ZipFile(archive, 'w') as z:
                z.writestr('ECG/a.csv', valid)
                z.writestr('ECG/b.csv', constant)
                z.writestr('ECG/c.csv', 'I,III\n1,2\n')
            first=tmp/'audit1.json'; second=tmp/'audit2.json'; merged=tmp/'merged.json'
            audit = self.scope['audit_cohort_chunk']
            import hashlib
            raw_fingerprint = self.scope['fingerprint_file'](archive)
            fingerprint = self.scope['verify_official_ecg_archive'](
                archive, raw_fingerprint, expected_size=archive.stat().st_size,
                expected_md5=hashlib.md5(archive.read_bytes()).hexdigest())
            diagnostics_raw_fp = self.scope['fingerprint_file'](diagnostics)
            diagnostics_fp = self.scope['verify_official_diagnostics'](
                diagnostics, diagnostics_raw_fp, expected_size=diagnostics.stat().st_size,
                expected_md5=hashlib.md5(diagnostics.read_bytes()).hexdigest())
            audit(diagnostics, archive, first, 0, 2, archive_fingerprint=fingerprint,
                  diagnostics_fingerprint=diagnostics_fp)
            audit(diagnostics, archive, second, 2, 2, archive_fingerprint=fingerprint,
                  diagnostics_fingerprint=diagnostics_fp)
            summary = self.scope['merge_audit_chunks']([first, second], merged)
            self.assertTrue(summary['complete'])
            statuses = [r['status'] for r in json.loads(merged.read_text())['records']]
            self.assertEqual(statuses, ['ok','constant_lead_II','missing_lead_II','missing_file'])
            with self.assertRaises(self.scope['InputError']):
                self.scope['merge_audit_chunks']([first, first], tmp/'bad.json')
            marker = tmp/'markers.json'
            marker.write_text(json.dumps({
                'a': {'qrs_onset_seconds':[.001,.5,1.5], 'r_peak_seconds':[.6,1.6]},
                'outside_audit': {'qrs_onset_seconds':[.5,1.5], 'r_peak_seconds':[.6,1.6]},
            }))
            out=tmp/'batch.json'
            joined=self.scope['build_batch_manifest'](merged, marker, archive, out, archive_fingerprint=fingerprint)
            from unittest.mock import patch
            with patch.dict(self.scope, verify_official_ecg_archive=lambda path, fp: fingerprint):
                replay = self.scope['build_batch_manifest'](merged, marker, archive, out)
                self.assertEqual(joined, replay)
            # The stable receipt intentionally omits the local path.
            self.assertNotIn('path', json.loads(out.read_text())['archive_fingerprint'])
            cfg = dict(self.scope['CONFIG'], batch_manifest_path=str(out), run_mode='batch',
                       record_limit=1, allow_unvalidated_fiducials_for_research=True,
                       allow_general_position_violation_for_research=True)
            with patch.dict(self.scope, _solver_fingerprint=lambda: (_ for _ in ()).throw(
                    RuntimeError('solver reached'))), patch('importlib.metadata.version', return_value='1'):
                with self.assertRaisesRegex(RuntimeError, 'solver reached'):
                    self.scope['run_batch'](dict(cfg, features_dir=str(tmp/'features')))

            self.assertEqual((joined['ready'], joined['missing_markers']), (1,0))
            self.assertEqual(joined['eligible_records'], 1)
            self.assertEqual(joined['extra_marker_records'], 1)
            self.assertEqual(joined['marker_coverage'], 1.0)
            self.assertEqual(joined['fiducial_count_mismatch_records'], 1)
            self.assertEqual(joined['first_qrs_near_start_records'], 1)
            member=json.loads(out.read_text())['records'][0]['zip_member']
            rows, total, meta = self.scope['batch_rows'](out, return_metadata=True)
            self.assertEqual((len(rows), total), (1, 1))
            self.assertEqual(meta['marker_coverage'], 1.0)
            raw=self.scope['load_lead_ii'](archive, zip_member=member)
            self.assertEqual(raw.size, 5000)
            document = json.loads(out.read_text())
            document['records'][0]['qrs_onset_seconds'][0] = .55
            out.write_text(json.dumps(document))
            with self.assertRaisesRegex(self.scope['InputError'], 'checksum'):
                self.scope['batch_rows'](out)

    def test_cohort_audit_resumes_verified_chunks_and_repairs_corruption(self):
        import hashlib
        import tempfile
        import zipfile
        np = self.scope['np']
        pd = self.scope['pd']
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            diagnostics = root / 'diagnostics.csv'
            pd.DataFrame({'FileName':['a','b','c','d'], 'Rhythm':['SR','AFIB','SR','SB']}).to_csv(
                diagnostics, index=False)
            archive = root / 'signals.zip'
            valid = 'II\n' + '\n'.join(str(x) for x in np.linspace(0, 1, 5000)) + '\n'
            constant = 'II\n' + '0\n' * 5000
            with zipfile.ZipFile(archive, 'w') as z:
                z.writestr('ECG/a.csv', valid)
                z.writestr('ECG/b.csv', constant)
                z.writestr('ECG/c.csv', valid)
                z.writestr('ECG/d.csv', valid)
            kwargs = {
                'expected_archive_size': archive.stat().st_size,
                'expected_archive_md5': hashlib.md5(archive.read_bytes()).hexdigest(),
                'expected_diagnostics_size': diagnostics.stat().st_size,
                'expected_diagnostics_md5': hashlib.md5(diagnostics.read_bytes()).hexdigest(),
                'chunk_size': 2
            }
            first = self.scope['run_cohort_audit'](diagnostics, archive, root/'audit', **kwargs)
            self.assertTrue(first['complete'])
            self.assertEqual((first['processed_chunks'], first['reused_chunks']), (2, 0))
            self.assertEqual(first['status_counts'], {'ok': 3, 'constant_lead_II': 1})
            self.assertEqual(first['diagnostics_fingerprint']['status'], 'verified')
            self.assertEqual(first['diagnostics_fingerprint']['sha256'],
                             self.scope['file_sha256'](diagnostics))
            self.assertGreaterEqual(first['elapsed_seconds'], 0)
            self.assertGreater(first['audit_output_bytes'], 0)
            self.assertGreater(first['records_per_second'], 0)
            second = self.scope['run_cohort_audit'](diagnostics, archive, root/'audit', **kwargs)
            self.assertEqual((second['processed_chunks'], second['reused_chunks']), (0, 2))
            # Stable content receipts permit reuse when identical bytes are restored
            # at a new path/inode in a fresh session.
            import shutil
            copied_archive = root/'copied-signals.zip'
            shutil.copyfile(archive, copied_archive)
            moved = self.scope['run_cohort_audit'](
                diagnostics, copied_archive, root/'audit', **kwargs)
            self.assertEqual((moved['processed_chunks'], moved['reused_chunks']), (0, 2))
            chunk = root/'audit'/'audit_000000_000002.json'
            document = json.loads(chunk.read_text())
            document['records'][0]['status'] = 'missing_file'
            chunk.write_text(json.dumps(document))
            third = self.scope['run_cohort_audit'](diagnostics, archive, root/'audit', **kwargs)
            self.assertEqual((third['processed_chunks'], third['reused_chunks']), (1, 1))
            merged = json.loads(Path(third['merged_audit_path']).read_text())
            self.assertEqual(merged['records'][0]['status'], 'ok')
            self.assertTrue(merged['integrity_sha256'])
            second_chunk = root/'audit'/'audit_000002_000004.json'
            second_document = json.loads(second_chunk.read_text())
            second_document['records'][0] = 'malformed-record-entry'
            second_chunk.write_text(json.dumps(second_document))
            fourth = self.scope['run_cohort_audit'](diagnostics, archive, root/'audit', **kwargs)
            self.assertEqual((fourth['processed_chunks'], fourth['reused_chunks']), (1, 1))
            repaired = json.loads(Path(fourth['merged_audit_path']).read_text())
            self.assertEqual(repaired['records'][2]['status'], 'ok')

    def test_incomplete_or_unverified_audit_cannot_build_batch_manifest(self):
        import hashlib
        import tempfile
        import zipfile
        np = self.scope['np']
        pd = self.scope['pd']
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            diagnostics = root/'diagnostics.csv'
            pd.DataFrame({'FileName':['a','b'], 'Rhythm':['SR','AFIB']}).to_csv(diagnostics,index=False)
            archive = root/'signals.zip'
            valid = 'II\n' + '\n'.join(str(x) for x in np.linspace(0,1,5000)) + '\n'
            with zipfile.ZipFile(archive,'w') as z:
                z.writestr('a.csv',valid)
                z.writestr('b.csv',valid)
            fingerprint = self.scope['fingerprint_file'](archive)
            diagnostics_fp = self.scope['verify_official_diagnostics'](
                diagnostics, self.scope['fingerprint_file'](diagnostics),
                expected_size=diagnostics.stat().st_size,
                expected_md5=hashlib.md5(diagnostics.read_bytes()).hexdigest())
            chunk = root/'chunk.json'
            self.scope['audit_cohort_chunk'](diagnostics,archive,chunk,0,1,
                                               archive_fingerprint=fingerprint,
                                               diagnostics_fingerprint=diagnostics_fp)
            merged = root/'merged.json'
            self.scope['merge_audit_chunks']([chunk],merged)
            markers = root/'markers.json'
            markers.write_text('{}')
            with self.assertRaisesRegex(self.scope['InputError'],'complete cohort audit'):
                self.scope['build_batch_manifest'](merged,markers,archive,root/'batch.json',
                                                    archive_fingerprint=fingerprint)
            # Complete audit with only an unverified fingerprint is still insufficient.
            self.scope['audit_cohort_chunk'](diagnostics,archive,chunk,0,2,
                                               archive_fingerprint=fingerprint,
                                               diagnostics_fingerprint=diagnostics_fp)
            self.scope['merge_audit_chunks']([chunk],merged)
            with self.assertRaisesRegex(self.scope['InputError'],'pinned size and MD5'):
                self.scope['build_batch_manifest'](merged,markers,archive,root/'batch.json',
                                                    archive_fingerprint=fingerprint)
            # An officially verified ECG ZIP is still insufficient if Diagnostics
            # itself was not matched to its pinned Figshare release.
            verified_archive = self.scope['verify_official_ecg_archive'](
                archive, fingerprint, expected_size=archive.stat().st_size,
                expected_md5=hashlib.md5(archive.read_bytes()).hexdigest())
            unverified_diagnostics = self.scope['fingerprint_file'](diagnostics)
            self.scope['audit_cohort_chunk'](
                diagnostics, archive, chunk, 0, 2,
                archive_fingerprint=verified_archive,
                diagnostics_fingerprint=unverified_diagnostics)
            self.scope['merge_audit_chunks']([chunk], merged)
            with self.assertRaisesRegex(self.scope['InputError'], 'official Diagnostics workbook'):
                self.scope['build_batch_manifest'](
                    merged, markers, archive, root/'batch.json',
                    archive_fingerprint=verified_archive)

    def test_downloaded_official_inputs_preserve_paths_and_audit_receipts(self):
        import tempfile
        from unittest.mock import patch
        calls = []
        def fake_download(file_id, destination, expected_size, expected_md5):
            destination = Path(destination)
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(b'fixture')
            receipt = {'file_id': file_id, 'status': 'verified',
                       'path': str(destination.resolve()), 'bytes': 7,
                       'md5': '0'*32, 'sha256': '1'*64}
            calls.append((file_id, destination.resolve(), expected_size, expected_md5))
            return receipt
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(self.scope, {'download_figshare_file': fake_download}):
                inputs = self.scope['download_official_inputs'](tmp)
            self.assertEqual([row[0] for row in calls], [15653771, 15651326])
            self.assertEqual(inputs['diagnostics_path'], str((Path(tmp)/'Diagnostics.xlsx').resolve()))
            self.assertEqual(inputs['ecg_archive_path'], str((Path(tmp)/'ECGData.zip').resolve()))
            self.assertEqual(inputs['diagnostics']['status'], 'verified')
            self.assertEqual(inputs['ecg_archive']['status'], 'verified')
            captured = {}
            def fake_audit(diagnostics_path, archive_path, output_dir, **kwargs):
                captured.update(diagnostics=Path(diagnostics_path), archive=Path(archive_path),
                                output=Path(output_dir), kwargs=kwargs)
                return {'complete': True}
            with patch.dict(self.scope, {'run_cohort_audit': fake_audit}):
                result = self.scope['run_downloaded_cohort_audit'](inputs, Path(tmp)/'audit', 25)
            self.assertTrue(result['complete'])
            self.assertEqual(captured['diagnostics'], Path(inputs['diagnostics_path']))
            self.assertEqual(captured['archive'], Path(inputs['ecg_archive_path']))
            self.assertIs(captured['kwargs']['archive_fingerprint'], inputs['ecg_archive'])
            self.assertIs(captured['kwargs']['diagnostics_fingerprint'], inputs['diagnostics'])
            with self.assertRaisesRegex(self.scope['InputError'], 'must be downloaded'):
                self.scope['run_downloaded_cohort_audit'](
                    {'diagnostics': inputs['diagnostics']}, Path(tmp)/'audit')

    def test_checkpoint_bundle_roundtrip_and_checksum_validation(self):
        import hashlib
        import tempfile
        import zipfile
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            audit = root/'audit'; cache = root/'cache'
            audit.mkdir(); cache.mkdir()
            (audit/'chunk.json').write_text('{"records":[1,2]}')
            (cache/'tda.json').write_text('{"cycles":[0.1,0.2]}')
            bundle = root/'checkpoint.zip'
            exported = self.scope['export_checkpoint_bundle'](
                bundle, {'audit':audit, 'cache':cache})
            self.assertEqual(exported['files'], 2)
            restored = root/'restored'
            imported = self.scope['import_checkpoint_bundle'](bundle, restored)
            self.assertEqual(imported['files'], 2)
            self.assertEqual((restored/'audit'/'chunk.json').read_bytes(),
                             (audit/'chunk.json').read_bytes())
            self.assertEqual((restored/'cache'/'tda.json').read_bytes(),
                             (cache/'tda.json').read_bytes())
            with self.assertRaisesRegex(self.scope['InputError'], 'must not already exist'):
                self.scope['import_checkpoint_bundle'](bundle, restored)

            bad_bundle = root/'bad-checkpoint.zip'
            payload = b'expected-content'
            manifest = {'schema':1,'files':[{
                'path':'cache/data.bin','bytes':len(payload),
                'sha256':hashlib.sha256(payload).hexdigest()}]}
            manifest['manifest_sha256'] = hashlib.sha256(
                self.scope['_canonical_json'](manifest)).hexdigest()
            with zipfile.ZipFile(bad_bundle,'w') as z:
                z.writestr('cache/data.bin',b'tampered-content')
                z.writestr('checkpoint_manifest.json',self.scope['_canonical_json'](manifest))
            with self.assertRaisesRegex(self.scope['InputError'], 'checksum mismatch'):
                self.scope['import_checkpoint_bundle'](bad_bundle,root/'bad-restore')
            self.assertFalse((root/'bad-restore').exists())

    def test_checkpoint_import_rejects_path_traversal(self):
        import tempfile
        import zipfile
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp)/'unsafe.zip'
            with zipfile.ZipFile(bundle,'w') as archive:
                archive.writestr('../escape.txt',b'no')
            with self.assertRaisesRegex(self.scope['InputError'],'unsafe path'):
                self.scope['import_checkpoint_bundle'](bundle,Path(tmp)/'restore')
            self.assertFalse((Path(tmp)/'escape.txt').exists())

    def test_batch_reuses_open_zip_for_multiple_records(self):
        import hashlib
        import tempfile
        import zipfile
        from unittest.mock import patch
        np = self.scope['np']
        calls = []
        cycles = [{'p':.2,'birth':.1,'death':.3,'T':1.,'A':.2,'x':.1,'y':-.2,'index':i} for i in range(5)]
        def fake_geometry(raw, fs, cache_dir, cloud=None, baseline=None, signature=None):
            path = Path(cache_dir) / 'fake.pdgm'
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'fake-pdgm')
            return path, baseline, signature, 'computed'
        def fake_tda(*args):
            calls.append(1)
            return {'cycles':cycles,'persistence_all':[.2]*5,'finite_h1_count':5,
                    'candidates_examined':5,'all_candidates_examined':True,
                    'conditional_top_n_certificate':True,'elapsed_seconds':.01}
        with tempfile.TemporaryDirectory() as tmp, \
             patch.dict(self.scope, {'cached_geometry':fake_geometry,
                                     'extract_cycle_candidates_from_pdgm':fake_tda,
                                     '_solver_fingerprint':lambda:'test'}), \
             patch.object(self.scope['importlib'].metadata, 'version', return_value='test'):
            tmp=Path(tmp); archive=tmp/'signals.zip'
            csv_text='II\n'+'\n'.join(map(str,np.linspace(0,1,5000)))+'\n'
            with zipfile.ZipFile(archive,'w') as z:
                z.writestr('one.csv',csv_text); z.writestr('two.csv',csv_text)
            archive_receipt = {**self.scope['fingerprint_file'](archive), 'status': 'verified'}
            records=[{'record_id':str(i),'raw_rhythm':'SR','signal_path':str(archive),'zip_member':name,
                      'qrs_onset_seconds':[.5,1.5],'r_peak_seconds':[.6,1.6]}
                     for i,name in enumerate(('one.csv','two.csv'))]
            for row in records:
                _, _, row['fiducial_diagnostics'] = self.scope['validate_record_fiducials'](
                    row['qrs_onset_seconds'], row['r_peak_seconds'],
                )
            manifest_doc = {
                'schema': 3, 'records': records, 'audit_complete': True,
                'archive_fingerprint': archive_receipt,
                'audit_integrity_sha256': 'b' * 64, 'marker_file_sha256': 'c' * 64,
                'eligible_records': len(records), 'ready': len(records),
                'missing_marker_records': 0, 'extra_marker_records': 0,
                'fiducial_count_mismatch_records': 0,
                'first_qrs_near_start_records': 0,
                'marker_coverage': 1.0,
            }
            manifest_doc['manifest_sha256'] = hashlib.sha256(
                self.scope['_canonical_json'](manifest_doc)
            ).hexdigest()
            path=tmp/'manifest.json'; path.write_text(json.dumps(manifest_doc))
            cfg=dict(self.scope['CONFIG'],batch_manifest_path=str(path),record_offset=0,
                     record_limit=2,cycles_max=5,use_cache=True,
                     allow_unvalidated_fiducials_for_research=True,
                     allow_general_position_violation_for_research=True,
                     cache_dir=str(tmp/'cache'),features_dir=str(tmp/'features'),
                     batch_state_dir=str(tmp/'batch-state'))
            original_zipfile=zipfile.ZipFile
            with patch.object(zipfile,'ZipFile',wraps=original_zipfile) as zip_open:
                summary=self.scope['run_batch'](cfg)
                self.assertEqual(zip_open.call_count,1)
            self.assertEqual((summary['completed'],summary['failed']),(2,0))
            self.assertEqual(len(calls),1)
            self.assertGreaterEqual(summary['elapsed_seconds'], 0)
            self.assertGreater(summary['feature_output_bytes'], 0)
            self.assertGreater(summary['cache_output_bytes'], 0)
            self.assertGreater(summary['records_per_second'], 0)
            self.assertTrue(summary['process_peak_rss_mb'] is None
                            or summary['process_peak_rss_mb'] > 0)

    def test_geometry_probe_representative_cache_reuses_and_invalidates_solver(self):
        import tempfile
        from unittest.mock import patch
        calls = []
        class Volume:
            def boundary_points(self):
                return [[.001, .5], [.002, .6], [.003, .7]]
        class Pair:
            def optimal_volume(self, **kwargs):
                calls.append(kwargs)
                return Volume()
        solver = {'sha': 'solver-a'}
        with tempfile.TemporaryDirectory() as tmp, \
             patch.dict(self.scope, {'_solver_fingerprint': lambda: solver['sha']}), \
             patch.object(self.scope['importlib'].metadata, 'version', return_value='5.4.0'):
            pdgm = Path(tmp) / 'probe.pdgm'
            pdgm.write_bytes(b'pdgm')
            first, hit1 = self.scope['_cached_geometry_probe_representative'](
                Pair(), 3, .1, .9, pdgm, tmp,
            )
            second, hit2 = self.scope['_cached_geometry_probe_representative'](
                Pair(), 3, .1, .9, pdgm, tmp,
            )
            self.assertFalse(hit1)
            self.assertTrue(hit2)
            self.assertEqual(first, second)
            self.assertEqual(len(calls), 1)
            solver['sha'] = 'solver-b'
            third, hit3 = self.scope['_cached_geometry_probe_representative'](
                Pair(), 3, .1, .9, pdgm, tmp,
            )
            self.assertFalse(hit3)
            self.assertEqual(len(calls), 2)
            self.assertEqual(len(list((Path(tmp) / 'probe_representatives').glob('*.json'))), 2)

    def test_fiducial_matching_is_one_to_one_and_tolerance_bounded(self):
        result = self.scope['compare_fiducial_series'](
            [1.0, 2.0, 3.0], [1.02, 2.2, 2.98], tolerance_ms=50,
        )
        self.assertEqual((result['tp'], result['fp'], result['fn']), (2, 1, 1))
        self.assertAlmostEqual(result['timing_mae_seconds'], .02, places=8)
        self.assertAlmostEqual(result['timing_bias_seconds'], 0.0, places=8)

    def test_fiducial_benchmark_reports_missing_and_extra_records_without_raw_ids(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            reference = {
                'metadata': {'annotation_source': 'synthetic-reference', 'sampling_hz': 500},
                'records': [
                    {'record_id': 'a', 'qrs_onset_seconds': [1, 2],
                     'r_peak_seconds': [1.1, 2.1]},
                    {'record_id': 'b', 'qrs_onset_seconds': [3, 4],
                     'r_peak_seconds': [3.1, 4.1]},
                ],
            }
            candidate = {
                'metadata': {'detector': 'synthetic', 'detector_version': '1'},
                'records': [
                    {'record_id': 'a', 'qrs_onset_seconds': [1.02, 2.3],
                     'r_peak_seconds': [1.12, 2.1]},
                    {'record_id': 'c', 'qrs_onset_seconds': [5, 6],
                     'r_peak_seconds': [5.1, 6.1]},
                ],
            }
            ref_path, cand_path = tmp / 'reference.json', tmp / 'candidate.json'
            out = tmp / 'benchmark.json'
            ref_path.write_text(json.dumps(reference))
            cand_path.write_text(json.dumps(candidate))
            result = self.scope['run_fiducial_benchmark'](
                ref_path, cand_path, tolerance_ms=50, output_path=out,
            )
            self.assertEqual(result['shared_record_count'], 1)
            self.assertEqual(result['missing_candidate_record_count'], 1)
            self.assertEqual(result['extra_candidate_record_count'], 1)
            self.assertEqual((result['qrs_onset']['tp'], result['qrs_onset']['fp'],
                              result['qrs_onset']['fn']), (1, 3, 3))
            self.assertEqual((result['r_peak']['tp'], result['r_peak']['fp'],
                              result['r_peak']['fn']), (2, 2, 2))
            self.assertNotIn('record_id', result['record_results'][0])
            self.assertTrue(out.is_file())
            self.assertEqual(result['status'], 'diagnostic_only_not_detector_approval')

    def test_fiducial_contract_flags_count_mismatch_without_hiding_it(self):
        qrs, r_peaks, report = self.scope['validate_record_fiducials'](
            [.001, .5, 1.5], [.6, 1.6],
        )
        self.assertEqual((len(qrs), len(r_peaks)), (3, 2))
        self.assertEqual(report['count_delta_qrs_minus_r'], 1)
        self.assertFalse(report['count_match'])
        self.assertTrue(report['first_qrs_near_start_5ms'])
        self.assertTrue(report['r_peak_alignment_valid'])
        with self.assertRaises(self.scope['InputError']):
            self.scope['validate_record_fiducials']([.5, 1.5], [.4, 1.6])
        with self.assertRaises(self.scope['InputError']):
            self.scope['validate_record_fiducials']([.5, 1.5], [.6, 10.1])

    def test_baseline_perturbation_is_deterministic_and_preserves_ecg_points(self):
        raw = self.scope['np'].linspace(0, 1, 5000)
        cloud, baseline = self.scope['preprocess_ecg'](raw, 500)
        first, delta1 = self.scope['perturb_baseline_cloud'](cloud, 1e-8, 7, 1)
        second, delta2 = self.scope['perturb_baseline_cloud'](cloud, 1e-8, 7, 1)
        self.scope['np'].testing.assert_array_equal(first, second)
        self.scope['np'].testing.assert_array_equal(delta1, delta2)
        self.scope['np'].testing.assert_array_equal(first[:, 0], cloud[:, 0])
        self.scope['np'].testing.assert_array_equal(first[1::2, 1], cloud[1::2, 1])
        self.assertFalse(self.scope['np'].array_equal(first[0::2, 1], cloud[0::2, 1]))
        with self.assertRaises(self.scope['InputError']):
            self.scope['perturb_baseline_cloud'](cloud, 0, 7, 1)

    def test_main_invokes_reference_fiducial_benchmark_stage(self):
        import tempfile
        from unittest.mock import patch
        calls = []
        def fake_preflight(**kwargs):
            return {'packages': {}, 'cpu_count': 2, 'memory_total_mb': 4096, 'disk_free_gb': 10}
        def fake_benchmark(reference_path, candidate_path, tolerance_ms, output_path):
            calls.append((reference_path, candidate_path, tolerance_ms, output_path))
            return {
                'status': 'diagnostic_only_not_detector_approval',
                'shared_record_count': 2,
                'qrs_onset': {'micro_f1': .9},
                'r_peak': {'micro_f1': .95},
                'promotion_decision': 'none',
            }
        with tempfile.TemporaryDirectory() as tmp:
            config = dict(
                self.scope['CONFIG'], run_fiducial_benchmark=True,
                fiducial_reference_path='reference.json',
                fiducial_candidate_path='candidate.json',
                run_id='fiducial-benchmark-test', run_state_dir=tmp,
                log_path=None, log_console=False,
            )
            with patch.dict(self.scope, {
                'preflight_environment': fake_preflight,
                'run_fiducial_benchmark': fake_benchmark,
            }):
                result = self.scope['main'](config)
            self.assertEqual(result['status'], 'COMPLETED')
            self.assertEqual(result['fiducial_benchmark']['status'],
                             'diagnostic_only_not_detector_approval')
            self.assertEqual(calls[0][:3], ('reference.json', 'candidate.json', 50.0))
            self.scope['LOG_STATE'].update({'run_id': None, 'path': None, 'console': False})

    def test_main_runs_geometry_probe_as_explicit_exploratory_stage(self):
        import tempfile
        from unittest.mock import patch
        calls = []
        def fake_preflight(**kwargs):
            calls.append(kwargs)
            return {'packages': {}, 'cpu_count': 2, 'memory_total_mb': 4096, 'disk_free_gb': 10}
        def fake_probe(paths, scales, seeds, max_pairs, cache_dir, output_path):
            self.assertEqual(paths, ['local-a.csv'])
            return {
                'status': 'exploratory_only_not_approved_for_paper_reproduction',
                'input_record_count': 1, 'variant_count': len(scales) * len(seeds),
                'promotion_decision': 'none',
                'geometry_cache_hits': 0, 'representative_cache_hits': 0,
            }
        with tempfile.TemporaryDirectory() as tmp:
            config = dict(
                self.scope['CONFIG'], run_geometry_sensitivity=True,
                general_position_paths=['local-a.csv'], run_id='geometry-probe-test',
                run_state_dir=tmp, log_path=None, log_console=False,
            )
            with patch.dict(self.scope, {
                'preflight_environment': fake_preflight,
                'run_geometry_sensitivity': fake_probe,
            }):
                result = self.scope['main'](config)
            self.assertTrue(calls[0]['require_tda'])
            self.assertEqual(result['geometry_sensitivity']['status'],
                             'exploratory_only_not_approved_for_paper_reproduction')
            self.assertEqual(result['status'], 'COMPLETED')
            self.scope['LOG_STATE'].update({'run_id': None, 'path': None, 'console': False})

    def test_main_pipeline_does_not_mutate_caller_config(self):
        import tempfile
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            config = dict(
                self.scope['CONFIG'], run_cohort_audit=True,
                run_id='pipeline-test', run_state_dir=tmp,
                log_path=None, log_console=False,
            )
            def fake_intake(_config):
                return {
                    'audit_path': str(Path(tmp) / 'audit.json'),
                    'archive_path': 'verified.zip',
                    'diagnostics_path': 'diagnostics.xlsx',
                    'audit': {
                        'total_records': 2, 'scanned_records': 2,
                        'complete': True, 'processed_chunks': 1, 'reused_chunks': 0,
                    },
                }
            with patch.dict(self.scope, {'run_data_intake': fake_intake}):
                result = self.scope['main'](config)
            self.assertEqual(result['status'], 'COMPLETED')
            self.assertIsNone(config.get('audit_path'))
            self.assertIsNone(config.get('batch_manifest_path'))
            self.scope['LOG_STATE'].update({'run_id': None, 'path': None, 'console': False})

    def test_classification_does_not_silently_skip_when_requested(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            config = dict(self.scope['CONFIG'], run_classification=True,
                          run_id='test-classification', run_state_dir=tmp,
                          log_path=None, log_console=False)
            with self.assertRaises(self.scope['InputError']):
                self.scope['main'](config)


if __name__ == '__main__':
    unittest.main()
