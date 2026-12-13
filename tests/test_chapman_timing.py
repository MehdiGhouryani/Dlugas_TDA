import json
from pathlib import Path
import unittest

import numpy as np

from research.probe_chapman_timing import representation, timing_status


class ChapmanTimingTests(unittest.TestCase):
    def test_interval_ownership(self):
        self.assertEqual(timing_status([.1, .4], [.2, .5]), 'aligned')
        self.assertEqual(timing_status([.1, .4], [.2, .3]), 'misaligned')
        self.assertEqual(timing_status([.1, .4], [.4, .6]), 'misaligned')
        self.assertEqual(timing_status([], [.2, .3]), 'incomplete')
        self.assertEqual(timing_status([-.01, .2], [.1, .3]), 'invalid_time')

    def test_grid_and_amplitude(self):
        raw = np.linspace(-1000, 1000, 5000)
        signal, fs, shift = representation(raw, 'interleaved1000')
        np.testing.assert_allclose(signal[1::2], raw/1000)
        np.testing.assert_allclose(signal[::2], np.median(raw)/1000)
        np.testing.assert_allclose(np.arange(1, 10000, 2)/fs+shift, np.arange(5000)/500)
        self.assertEqual(len(representation(raw, 'poly250')[0]), 2500)
        self.assertEqual(representation(raw, 'raw500')[0][0], -1.)
        with self.assertRaises(ValueError):
            representation(np.ones(5000), 'raw500')

    def test_timing_report_accounts_for_all_records(self):
        root = Path(__file__).resolve().parents[1]/'research'
        report = json.loads((root/'CHAPMAN_TIMING_100.json').read_text())
        for name, row in report['modes'].items():
            self.assertEqual(sum(row['status'].values()), 100)
            self.assertEqual(sum(row['paired'].values()), 100)
            self.assertEqual(sum(sum(g.values()) for g in row['by_rhythm'].values()), 100)
            self.assertLessEqual(row['within_150ms'], row['status'].get('aligned', 0))
            if name.startswith('paper_v2'):
                self.assertEqual(row['onsets'], 0)
            if name.startswith('replay_v3'):
                self.assertGreater(row['onsets'], 0)


class CohortTimingTests(unittest.TestCase):
    def test_count_agreement_is_independent_of_alignment(self):
        from research.screen_chapman_wqrs import summarize, classify
        q = np.array([.25, .75])
        r = np.array([.24, .84])
        self.assertEqual(classify(q, r), 'misaligned')
        self.assertEqual(classify(q, q+.15), 'aligned_150ms')
        self.assertEqual(classify(q, q+.16), 'aligned_long_gap')
        summary = summarize([(0, 'SR', classify(q, r), 2, 2, 2)])
        self.assertEqual(summary['aligned'], 0)
        self.assertEqual(summary['qrs_count_comparison']['wqrs']['exact'], 1)

    def test_cohort_reproduces_previous_wfdb_sample(self):
        root = Path(__file__).resolve().parents[1]/'research'
        result = json.loads((root/'CHAPMAN_WQRS_COHORT.json').read_text())
        prior = json.loads((root/'CHAPMAN_TIMING_100.json').read_text())
        sample = result['seed_2024_check']
        baseline = prior['modes']['WQRS2010_poly250']
        self.assertEqual(sample['onsets'], baseline['onsets'])
        self.assertEqual(sample['peaks'], prior['counts']['peaks'])
        self.assertEqual(sample['aligned'], baseline['status']['aligned'])
        self.assertEqual(sample['status']['aligned_150ms'], baseline['within_150ms'])
        for code, group in sample['rhythm_counts'].items():
            self.assertEqual(group.get('aligned_150ms', 0), baseline['by_rhythm'][code].get('aligned', 0))
        cohort = result['cohort']
        self.assertEqual(sum(cohort['status'].values()), 10646)
        self.assertEqual(sum(sum(g.values()) for g in cohort['rhythm_counts'].values()), 10646)
        pilot = json.loads((root/'OFFICIAL_PILOT_10.json').read_text())
        self.assertEqual(pilot['qrs_count_check']['random_sample']['exact'],
                         sample['qrs_count_comparison']['neurokit']['exact'])
