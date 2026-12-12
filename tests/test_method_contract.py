import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PaperMethodContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.contract = json.loads((ROOT / "configs" / "method_contract.json").read_text())
        cls.grid = json.loads((ROOT / "configs" / "model_grid.json").read_text())

    def test_contract_is_explicitly_not_a_runnable_notebook(self):
        self.assertEqual(
            self.contract["status"],
            "paper_text_specification_locked_not_runnable",
        )

    def test_exact_five_per_cycle_and_thirteen_global_features(self):
        features = self.contract["features"]
        self.assertEqual(len(features["per_cycle_order"]), 5)
        self.assertEqual(len(features["global_order"]), 13)
        self.assertEqual(features["schema"], "5*N+13")
        for n in range(5, 31):
            self.assertEqual(5 * n + 13, len(features["per_cycle_order"]) * n + 13)

    def test_author_code_feature_schema_is_distinct(self):
        author = self.contract["features"]["author_code_compat"]
        self.assertEqual(author["intermediate_feature_schema"], "6N+14")
        self.assertEqual(author["model_feature_schema"], "5N+14")
        self.assertEqual(author["cycle_entropy_coordinates"], "effective_xy")
        self.assertIn("mean_death_radius", author["retained_global_features"])
        self.assertIn("global_persistence_shannon_entropy", author["omitted_global_features"])
        self.assertTrue(author["per_cycle_death_radius_removed_before_modeling"])

    def test_effective_centroid_formulas_follow_paper_text(self):
        qrs = self.contract["qrs"]
        self.assertEqual(
            qrs["effective_centroid_time"],
            "time_of_subsequent_QRS_onset - representative_centroid_time",
        )
        coordinates = self.contract["cycles"]["effective_coordinates"]
        self.assertEqual(coordinates["x"], "subsequent_QRS_onset_time - T")
        self.assertEqual(coordinates["y"], "(A - baseline) / (1 - baseline)")

    def test_general_position_gate_is_explicit_in_method_contract(self):
        geometry = self.contract["preprocessing"]["geometry_general_position"]
        self.assertEqual(geometry["status"], "known_violation_in_exact_paper_text_point_cloud")
        self.assertEqual(geometry["baseline_points_per_5000_sample_record"], 5000)
        self.assertEqual(geometry["minimum_known_collinear_triples_per_record"], 20820835000)
        self.assertIn("do not silently jitter", geometry["paper_text_policy"])
        self.assertIn("geometry_pdgm_independent_of_qrs", self.contract["cache"]["layers"])

    def test_cycle_entropy_ambiguity_is_explicit(self):
        entropy = self.contract["features"]["cycle_entropy"]
        self.assertEqual(entropy["status"], "paper_wording_ambiguous_unresolved")
        self.assertEqual(set(entropy["candidate_modes"]), {"raw_centroid_TA", "effective_xy_author_code"})
        self.assertIn("explicit_invalid_status", entropy["invalid_policy"])

    def test_paper_filter_and_author_rescue_are_separate(self):
        cycles = self.contract["cycles"]
        self.assertEqual(
            cycles["paper_text_filter"]["keep_when"],
            "A <= (1 - baseline) / 2",
        )
        self.assertIn("increase threshold by 0.1", cycles["author_code_compat"]["rescue"])
        self.assertTrue(cycles["author_code_compat"]["N_dependent"])

    def test_baseline_insertion_has_paper_time_origin(self):
        insertion = self.contract["preprocessing"]["baseline_insertion"]
        self.assertEqual(insertion["order"], "baseline, raw[0], baseline, raw[1], ...")
        self.assertEqual(insertion["point_count"], 10000)
        self.assertEqual(insertion["first_time_seconds"], 0.001)
        self.assertEqual(insertion["step_seconds"], 0.001)

    def test_detector_is_not_misrepresented_as_already_validated(self):
        qrs = self.contract["qrs"]
        self.assertEqual(qrs["implementation_status"], "historical_2002_and_maintained_2010_wqrs_sources_pinned; neither validated_on_target_chapman_ecg")
        author = qrs["author_code_path"]
        self.assertEqual(author["processed_input_sampling_hz"], 1000)
        self.assertEqual(author["author_constructor_sampling_hz"], 500)
        self.assertIn("not established", author["similarly_named_candidate_port"]["caveat"])

    def test_official_wfdb_detector_candidate_is_pinned_but_not_promoted(self):
        candidate = self.contract["qrs"]["official_wfdb_candidate"]
        self.assertEqual(candidate["source_path"], "app/wqrs.c")
        self.assertEqual(candidate["source_commit"], "dab2ba403d46648fa314667c9b5400daa0d77ff4")
        self.assertEqual(candidate["status"], "fidelity_candidate_pending_real_ecg_and_unit_scaling_validation")
        self.assertEqual(candidate["output_semantics"]["normal_annotation"], "QRS onset time")
        self.assertEqual(candidate["signal_scale"]["status"], "unresolved")

    def test_historical_wqrs_2002_source_is_pinned_but_not_promoted(self):
        candidate = self.contract["qrs"]["historical_wqrs_2002_candidate"]
        self.assertEqual(candidate["source_commit"], "fe7e0a7e89e27f0820694801a11e1e14048eb315")
        self.assertEqual(candidate["source_blob_sha"], "ef61fbbe01db15ea1ef7a93198f7f5a0196b0cdd")
        self.assertEqual(candidate["output_semantics"]["normal_annotation"], "QRS onset time")
        self.assertTrue(candidate["remaining_differences_from_paper_text"])
        self.assertEqual(candidate["status"], "historically_closer_fidelity_candidate_pending_rebuild_and_validation")

    def test_detector_sensitivity_sweep_covers_mains_and_resampling(self):
        sweep = self.contract["qrs"]["detector_sensitivity_plan"]
        self.assertEqual(sweep["mains_frequency_hz"], [50, 60])
        self.assertIn("WFDB_R_120_or_150_Hz", sweep["wqrs_resampling_modes"])
        self.assertEqual(sweep["normalized_signal_scale_mV_sensitivity"], [0.25, 1, 4])

    def test_author_code_cv_and_metric_issues_remain_explicit(self):
        author = self.contract["classification"]["author_code_compat"]
        self.assertTrue(author["afib_and_morphological_fold_strata_swapped"])
        self.assertEqual(author["reported_positive_class"], 0)
        self.assertTrue(author["knn_scales_train_and_test_independently"])
        self.assertTrue(author["qda_rank_filtering_before_cv"])
        self.assertTrue(author["knn_svm_f1_ppv_npv_use_last_fold_in_training_scripts"])

    def test_full_model_grid_arithmetic(self):
        n_models = sum(m["candidate_count"] for m in self.grid["models"].values())
        candidates = n_models * len(self.grid["N_values"]) * len(self.grid["tasks"].keys())
        self.assertEqual(candidates, 4446)
        self.assertEqual(candidates * self.grid["folds"], 22230)
        self.assertEqual(candidates * self.grid["folds"], self.grid["expected_fold_evaluations"])


if __name__ == "__main__":
    unittest.main()
