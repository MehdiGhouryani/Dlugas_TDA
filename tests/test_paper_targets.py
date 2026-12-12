import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PaperTargetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.targets = json.loads((ROOT / "configs" / "paper_targets.json").read_text())

    def test_top_gbm_targets_match_paper_tables(self):
        tasks = self.targets["tasks"]
        self.assertEqual(tasks["afib_vs_non_afib"]["optimal_N"], 20)
        self.assertEqual(tasks["afib_vs_non_afib"]["f1"], {"mean": 0.967, "sd": 0.003})
        self.assertEqual(tasks["arrhythmia_vs_normal_sinus_rhythm"]["optimal_N"], 12)
        self.assertEqual(tasks["arrhythmia_vs_normal_sinus_rhythm"]["f1"], {"mean": 0.839, "sd": 0.011})
        self.assertEqual(tasks["morphological_arrhythmia_vs_sr_sb_st"]["optimal_N"], 10)
        self.assertEqual(tasks["morphological_arrhythmia_vs_sr_sb_st"]["f1"], {"mean": 0.943, "sd": 0.004})

    def test_cohort_deviation_is_nonblocking_but_explicit(self):
        cohort = self.targets["cohort_reconciliation"]
        self.assertEqual(cohort["physical_qc_records"] - cohort["paper_reported_records"], 41)
        self.assertEqual(cohort["difference_records"], 41)
        self.assertIn("retain all 10646", cohort["current_project_policy"])

    def test_paper_rf_n_discrepancy_is_not_silently_normalized(self):
        self.assertTrue(any("Random Forest reports N=4" in item for item in self.targets["caveats"]))


if __name__ == "__main__":
    unittest.main()
