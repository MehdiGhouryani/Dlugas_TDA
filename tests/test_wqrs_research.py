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
