"""Offline unit tests for the dense MIT-BIH WQRS benchmark helpers."""
import importlib.util
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
HAS_NUMPY = importlib.util.find_spec("numpy") is not None


@unittest.skipUnless(HAS_NUMPY, "NumPy required")
class MITBIHProbeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location(
            "wqrs_mitdb_probe", ROOT / "research" / "probe_wqrs_mitdb.py"
        )
        cls.module = importlib.util.module_from_spec(spec)
        research_path = str(ROOT / "research")
        sys.path.insert(0, research_path)
        try:
            with patch.dict(sys.modules, {"wfdb": types.ModuleType("wfdb")}):
                spec.loader.exec_module(cls.module)
        finally:
            sys.path.remove(research_path)

    def test_reference_beat_times_excludes_nonbeat_annotations(self):
        annotation = types.SimpleNamespace(
            fs=360,
            sample=[0, 36, 72, 108, 144],
            symbol=["+", "N", "V", "~", "A"],
        )
        times = self.module.reference_beat_times(annotation, 360)
        self.assertEqual(times.tolist(), [0.1, 0.2, 0.4])

    def test_reference_beat_times_uses_signal_fs_when_annotation_fs_missing(self):
        annotation = types.SimpleNamespace(fs=None, sample=[180, 360], symbol=["N", "V"])
        self.assertEqual(
            self.module.reference_beat_times(annotation, 360).tolist(),
            [0.5, 1.0],
        )

    def test_one_to_one_match_counts_and_metrics(self):
        import numpy as np
        result = self.module.match_counts(
            np.asarray([1.0, 2.0, 3.0]),
            np.asarray([1.02, 1.04, 3.10, 4.0]),
            tolerance_seconds=0.15,
        )
        self.assertEqual((result["tp"], result["fp"], result["fn"]), (2, 2, 1))
        self.assertAlmostEqual(result["sensitivity"], 2 / 3)
        self.assertAlmostEqual(result["positive_predictive_value"], 0.5)

    def test_full_mitbih_manifest_has_48_unique_standard_records(self):
        records = self.module.MITBIH_RECORDS
        self.assertEqual(len(records), 48)
        self.assertEqual(len(set(records)), 48)
        self.assertEqual(records[0], "100")
        self.assertEqual(records[-1], "234")
        self.assertNotIn("110", records)
        self.assertIn("201", records)
        self.assertIn("234", records)

    def test_mode_matrix_covers_native_and_two_wfdb_resample_rates(self):
        labels = [row[0] for row in self.module.MODE_SPECS]
        self.assertIn("native_250hz_mains_50hz", labels)
        self.assertIn("native_250hz_mains_60hz", labels)
        self.assertIn("resampled_150hz_mains_50hz", labels)
        self.assertIn("resampled_120hz_mains_60hz", labels)


if __name__ == "__main__":
    unittest.main()
