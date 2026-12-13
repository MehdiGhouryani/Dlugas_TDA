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
