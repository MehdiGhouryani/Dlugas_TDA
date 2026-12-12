"""Validate research-probe time conversion and one-to-one matching."""
import importlib.util
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(importlib.util.find_spec('numpy') is not None, 'NumPy required')
class WQRSProbeChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location('wqrs_research_probe', ROOT/'research/probe_wqrs_qtdb.py')
        cls.module = importlib.util.module_from_spec(spec)
        # Probe matching itself does not require installing WFDB in CI.
        with patch.dict(sys.modules, {'wfdb': types.ModuleType('wfdb')}):
            spec.loader.exec_module(cls.module)

    def test_detector_command_pins_mains_threshold_and_resampling(self):
        command = self.module.detector_command('/tmp/wqrs', '/tmp/derived', True, 50, 125)
        self.assertEqual(command, ['/tmp/wqrs', '-r', 'derived', '-s', '0',
                                   '-p', '50', '-m', '125', '-R'])
        with self.assertRaises(ValueError):
            self.module.detector_command('/tmp/wqrs', '/tmp/derived', False, 55, 100)
        with self.assertRaises(ValueError):
            self.module.detector_command('/tmp/wqrs', '/tmp/derived', False, 60, 0)

    def test_annotation_frequency_takes_precedence_over_signal_frequency(self):
        ann=types.SimpleNamespace(fs=120, sample=[120,240])
        self.assertEqual(self.module.annotation_seconds(ann,500).tolist(),[1.,2.])
        ann.fs=None
        self.assertEqual(self.module.annotation_seconds(ann,500).tolist(),[.24,.48])
        ann.fs=0
        with self.assertRaises(ValueError):self.module.annotation_seconds(ann,500)

    def test_manual_qrs_onset_excludes_p_wave_and_incomplete_pairs(self):
        ann=types.SimpleNamespace(sample=[10,15,18,20,25,30,35],symbol=['(','p',')','(','N',')','('])
        self.assertEqual(self.module.manually_annotated_onsets(ann,100).tolist(),[.2])

    def test_detection_is_not_reused_for_two_reference_onsets(self):
        import numpy as np
        errors=self.module.match(np.array([1.,1.1]),np.array([1.05]),.15)
        self.assertEqual(len(errors),1)


if __name__=='__main__': unittest.main()


@unittest.skipUnless(importlib.util.find_spec('numpy') is not None, 'NumPy required')
class QTDBChannelAwareOnsetChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location(
            'qtdb_onset_benchmark', ROOT/'research/run_qtdb_onset_benchmark.py'
        )
        cls.module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {'wfdb': types.ModuleType('wfdb')}):
            spec.loader.exec_module(cls.module)

    def test_q1c_onsets_are_split_by_annotation_channel(self):
        ann = types.SimpleNamespace(
            sample=[10, 15, 20, 30, 35, 40],
            symbol=['(', 'N', ')', '(', 'V', ')'],
            chan=[0, 0, 0, 1, 1, 1],
            fs=100,
        )
        result = self.module.manual_qrs_onsets_by_channel(ann, 100, 2)
        self.assertEqual(result[0].tolist(), [0.1])
        self.assertEqual(result[1].tolist(), [0.3])

    def test_q1c_parser_rejects_cross_channel_pairs_and_long_gaps(self):
        ann = types.SimpleNamespace(
            sample=[0, 10, 20, 60, 90, 100],
            symbol=['(', 'N', ')', '(', 'V', ')'],
            chan=[0, 1, 0, 0, 0, 0],
            fs=100,
        )
        result = self.module.manual_qrs_onsets_by_channel(ann, 100, 2)
        self.assertEqual(result, {})

    def test_invalid_annotation_channel_fails_loudly(self):
        ann = types.SimpleNamespace(
            sample=[10, 15],
            symbol=['(', 'N'],
            chan=[2, 2],
            fs=100,
        )
        with self.assertRaises(ValueError):
            self.module.manual_qrs_onsets_by_channel(ann, 100, 2)

    def test_channel_specific_wqrs_command(self):
        command = self.module.detector_command(
            '/tmp/wqrs', '/data/qtdb/sel100', channel=1, mains_hz=50, threshold_microvolts=125
        )
        self.assertEqual(
            command,
            ['/tmp/wqrs', '-r', 'sel100', '-s', '1', '-p', '50', '-m', '125'],
        )

    def test_multitolerance_matching_is_one_to_one(self):
        import numpy as np
        result = self.module.match_errors(
            np.asarray([1.0, 1.1]), np.asarray([1.05]), 0.15
        )
        self.assertEqual(len(result), 1)
        self.assertAlmostEqual(abs(result[0]), 50.0, places=6)



class PaperTextWQRSV2SourceChecks(unittest.TestCase):
    def test_v1_source_is_retained_as_historical_candidate(self):
        source = (ROOT/'research/wqrs_paper_text.c').read_text(encoding='utf-8')
        self.assertIn('for (tt = tmax; tt > t - EyeClosing/2; tt--)', source)
        self.assertIn('for (tt = tmax; tt < t + EyeClosing/2; tt++)', source)

    def test_v2_local_searches_restart_from_threshold_crossing(self):
        source = (ROOT/'research/wqrs_paper_text_v2.c').read_text(encoding='utf-8')
        self.assertIn('for (tt = t; tt > t - EyeClosing/2; tt--)', source)
        self.assertIn('for (tt = t+1; tt < t + EyeClosing/2; tt++)', source)
        self.assertIn('ltsamp(tt) >= end_level', source)
        self.assertNotIn('for (tt = tmax;', source)
        self.assertIn('v2 correction: the paper specifies', source)

