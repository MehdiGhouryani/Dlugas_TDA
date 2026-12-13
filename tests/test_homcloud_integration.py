"""Optional real HomCloud/PuLP round-trip checks.

These tests are skipped in the lightweight GitHub CI environment when HomCloud or
PuLP is absent. Run them in the pinned Kaggle environment before full-cohort TDA.
They verify PDGM persistence/reopen behavior on a small general-position cloud;
they do not validate the paper's baseline-interleaved ECG geometry.
"""
import importlib.util
import tempfile
import unittest
from pathlib import Path

HAS_DEPS = all(importlib.util.find_spec(name) is not None for name in ("numpy", "homcloud", "pulp"))


@unittest.skipUnless(HAS_DEPS, "HomCloud and PuLP are required for the real PDGM integration test")
class HomCloudPDGMIntegration(unittest.TestCase):
    def test_canonical_alpha_ignores_simplex_enumeration_order(self):
        from unittest.mock import patch
        import homcloud.alpha_filtration as af
        import numpy as np
        from research.probe_chapman_timing import notebook_scope

        ns = notebook_scope()
        cloud, _ = ns['preprocess_ecg'](np.random.default_rng(42).normal(size=5000))
        saved = cloud.copy()
        pairs = af.compute_simplex_alpha_pairs(cloud, 2, False, None)
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp)/'a.pdgm', Path(tmp)/'b.pdgm'
            with patch.object(af, 'compute_simplex_alpha_pairs',
                              side_effect=[pairs.copy(), pairs[::-1]]):
                ns['canonical_alpha_diagram'](cloud, a)
                ns['canonical_alpha_diagram'](cloud, b)
            self.assertGreater(a.stat().st_size, 0)
            self.assertEqual(ns['alpha_payload_digest'](a), ns['alpha_payload_digest'](b))
        np.testing.assert_array_equal(cloud, saved)

    def test_homcloud_bottleneck_and_wasserstein_diagram_distances(self):
        import homcloud.interface as hc
        import numpy as np

        left = hc.PD.from_birth_death(
            1, np.asarray([0.1, 0.2]), np.asarray([0.5, 0.7])
        )
        identical = hc.PD.from_birth_death(
            1, np.asarray([0.1, 0.2]), np.asarray([0.5, 0.7])
        )
        shifted = hc.PD.from_birth_death(
            1, np.asarray([0.11, 0.2]), np.asarray([0.51, 0.7])
        )
        self.assertAlmostEqual(hc.distance.bottleneck(left, identical, delta=0.0), 0.0)
        self.assertAlmostEqual(hc.distance.bottleneck(left, shifted, delta=0.0), 0.01)
        wasserstein = hc.distance.wasserstein(
            left, shifted, power=2, internal_p=float("inf"), delta=0.0
        )
        self.assertGreater(wasserstein, 0.0)

    def test_general_position_probe_matches_representatives_one_to_one_and_to_diagonal(self):
        import importlib.util
        import numpy as np

        path = Path(__file__).resolve().parents[1] / "research" / "probe_ecg_general_position.py"
        spec = importlib.util.spec_from_file_location("gp_probe", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        references = [
            {"birth": 0.1, "death": 0.5},
            {"birth": 0.2, "death": 0.6},
        ]
        targets = module._representative_targets(
            references,
            np.asarray([0, 1, 2]),
            np.asarray([0.2, 0.1, 0.7]),
            np.asarray([0.6, 0.5, 0.8]),
        )
        self.assertEqual([item["pair_index"] for item in targets], [1, 0])
        self.assertEqual(len({item["pair_index"] for item in targets}), 2)
        diagonal = module._representative_targets(
            [{"birth": 0.1, "death": 0.11}],
            np.asarray([0]),
            np.asarray([1.0]),
            np.asarray([1.1]),
        )
        self.assertTrue(diagonal[0]["matched_to_diagonal"])
        self.assertIsNone(diagonal[0]["pair_index"])

    def test_probe_loads_exact_paper_interleaving_and_reports_baseline_line(self):
        import importlib.util
        import numpy as np
        import pandas as pd

        path = Path(__file__).resolve().parents[1] / "research" / "probe_ecg_general_position.py"
        spec = importlib.util.spec_from_file_location("gp_probe_geometry", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        raw = np.sin(np.linspace(0.0, 14.0 * np.pi, 5000)) + 0.07 * np.cos(np.linspace(0.0, 3.0 * np.pi, 5000))
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "synthetic.csv"
            pd.DataFrame({" II ": raw}).to_csv(csv_path, index=False)
            cloud, baseline = module.load_paper_cloud(csv_path)

        normalized = (raw - raw.min()) / np.ptp(raw)
        self.assertEqual(cloud.shape, (10000, 2))
        np.testing.assert_allclose(cloud[:, 0], np.arange(1, 10001) / 1000.0, rtol=0, atol=0)
        np.testing.assert_allclose(cloud[0::2, 1], baseline, rtol=0, atol=0)
        np.testing.assert_allclose(cloud[1::2, 1], normalized, rtol=0, atol=5e-16)
        report = module.general_position_report(cloud, baseline)
        self.assertEqual(report["status"], "known_violation")
        self.assertEqual(report["baseline_line_points"], 5000)
        self.assertEqual(report["baseline_line_collinear_triples_lower_bound"], 20820835000)

    def test_probe_run_accepts_multiple_records_without_emitting_paths(self):
        import importlib.util
        import json
        from unittest.mock import patch
        import numpy as np

        path = Path(__file__).resolve().parents[1] / "research" / "probe_ecg_general_position.py"
        spec = importlib.util.spec_from_file_location("gp_probe_multi", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        cloud = np.column_stack((np.arange(10000) / 1000.0, np.zeros(10000)))
        base_result = {
            "finite_h1": 1,
            "top30_persistence": [0.2],
            "top_pair_records": [{
                "reference_rank": 1, "pair_index": 0, "birth": 0.1, "death": 0.3,
                "persistence": 0.2, "birth_death_linf": 0.0,
                "matched_to_diagonal": False, "boundary_indices": [1, 2],
                "centroid": [0.0015, 0.2],
            }],
            "_finite_births": np.asarray([0.1]),
            "_finite_deaths": np.asarray([0.3]),
            "elapsed_seconds": 0.01,
            "pdgm_bytes": 10,
        }
        candidate_result = dict(base_result)
        candidate_result["top_pair_records"] = [dict(base_result["top_pair_records"][0])]
        candidate_result["top_pair_records"][0]["birth_death_linf"] = 0.0
        with patch.object(module, "load_paper_cloud", return_value=(cloud, 0.5)), \
             patch.object(module, "run_variant", side_effect=[base_result, candidate_result, base_result, candidate_result]), \
             patch.object(module, "compare", return_value={"bottleneck_linf": 0.0}):
            result = module.run(
                [Path("record_a.csv"), Path("record_b.csv")],
                scales=[1e-10], seeds=[7], max_pairs=1
            )
        self.assertEqual(result["input_record_count"], 2)
        self.assertEqual([item["input_index"] for item in result["records"]], [1, 2])
        self.assertEqual(len(result["records"][0]["variants"]), 1)
        self.assertNotIn("record_a.csv", json.dumps(result))
        self.assertNotIn("record_b.csv", json.dumps(result))

    def test_pdgm_roundtrip_preserves_diagram_and_optimal_volume(self):
        import homcloud.interface as hc
        import numpy as np

        rng = np.random.default_rng(20261212)
        cloud = rng.uniform(0.0, 1.0, size=(32, 2))
        with tempfile.TemporaryDirectory() as tmp:
            pdgm_path = Path(tmp) / "roundtrip.pdgm"
            with hc.PDList.from_alpha_filtration(
                cloud,
                no_squared=True,
                save_boundary_map=True,
                save_phtrees=True,
                save_to=str(pdgm_path),
            ) as original:
                original_diagram = original.dth_diagram(1)
                births = np.asarray(original_diagram.births, dtype=float).copy()
                deaths = np.asarray(original_diagram.deaths, dtype=float).copy()
                finite = np.flatnonzero(np.isfinite(births) & np.isfinite(deaths))
                self.assertGreater(len(finite), 0)
                pair_index = max(finite.tolist(), key=lambda i: (deaths[i] - births[i], -i))
                original_boundary = np.asarray(
                    original_diagram.pair(pair_index).optimal_volume(
                        solver="PULP_CBC_CMD", solver_options={"msg": False}
                    ).boundary_points(),
                    dtype=float,
                )
                original_tree = original_diagram.load_phtrees()
                self.assertIsNotNone(original_tree)

            self.assertTrue(pdgm_path.is_file())
            self.assertGreater(pdgm_path.stat().st_size, 0)

            with hc.PDList(str(pdgm_path)) as reopened:
                reopened_diagram = reopened.dth_diagram(1)
                np.testing.assert_array_equal(np.asarray(reopened_diagram.births), births)
                np.testing.assert_array_equal(np.asarray(reopened_diagram.deaths), deaths)
                reopened_boundary = np.asarray(
                    reopened_diagram.pair(pair_index).optimal_volume(
                        solver="PULP_CBC_CMD", solver_options={"msg": False}
                    ).boundary_points(),
                    dtype=float,
                )
                reopened_tree = reopened_diagram.load_phtrees()
                self.assertIsNotNone(reopened_tree)

            original_boundary = np.unique(original_boundary, axis=0)
            reopened_boundary = np.unique(reopened_boundary, axis=0)
            np.testing.assert_array_equal(original_boundary, reopened_boundary)


if __name__ == "__main__":
    unittest.main()
