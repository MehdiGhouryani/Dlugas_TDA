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
