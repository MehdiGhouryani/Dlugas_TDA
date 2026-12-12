"""Exploratory General Position sensitivity probe for one local official ECG record.

The exact paper-text cloud is preserved as the unperturbed baseline. Variants perturb
only inserted baseline-point amplitudes by deterministic, explicitly non-paper jitter.
The script emits record-level-derived geometry summaries only; it never writes ECG samples or record IDs. Its JSON output must remain local and must not be committed to this public repository.
"""
import argparse
import importlib.metadata
import json
import tempfile
import time
from pathlib import Path

import homcloud.interface as hc
import numpy as np
import pandas as pd


def load_paper_cloud(path):
    data = pd.read_csv(path, usecols=["II"])["II"].to_numpy(dtype=float)
    if data.shape != (5000,) or not np.isfinite(data).all() or np.ptp(data) == 0:
        raise ValueError("Input must be a finite, nonconstant 5,000-sample Lead-II record")
    normalized = (data - data.min()) / np.ptp(data)
    baseline = float(np.median(normalized))
    amplitudes = np.empty(10000, dtype=float)
    amplitudes[0::2] = baseline
    amplitudes[1::2] = normalized
    cloud = np.column_stack((np.arange(1, 10001, dtype=float) / 1000.0, amplitudes))
    return cloud, baseline


def general_position_report(cloud, baseline):
    inserted = np.asarray(cloud)[0::2, 1]
    count = int(np.count_nonzero(inserted == baseline))
    return {
        "status": "known_violation" if count >= 3 else "not_proven",
        "baseline_line_points": count,
        "baseline_line_collinear_triples_lower_bound": int(count * (count - 1) * (count - 2) // 6) if count >= 3 else 0,
    }


def boundary_indices(points):
    x = np.asarray(points, dtype=float)[:, 0]
    indices = np.rint(x * 1000.0).astype(int) - 1
    if np.any(indices < 0) or np.any(indices >= 10000):
        raise ValueError("Boundary x-coordinate does not map to the 1 ms paper grid")
    return sorted(set(int(x) for x in indices))


def run_variant(cloud, max_pairs):
    started = time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        pdgm_path = Path(tmp) / "variant.pdgm"
        with hc.PDList.from_alpha_filtration(
            cloud, no_squared=True, save_boundary_map=True, save_to=str(pdgm_path)
        ) as pdlist:
            diagram = pdlist.dth_diagram(1)
            births = np.asarray(diagram.births, dtype=float)
            deaths = np.asarray(diagram.deaths, dtype=float)
            finite = np.flatnonzero(np.isfinite(births) & np.isfinite(deaths))
            order = sorted(finite.tolist(), key=lambda i: (-(deaths[i] - births[i]), i))
            if len(order) < max_pairs:
                raise ValueError("Too few finite H1 pairs for the requested representative comparison")
            persistence = np.asarray([deaths[i] - births[i] for i in order[:30]], dtype=float)
            boundary_sets, centroids = [], []
            for index in order[:max_pairs]:
                points = np.asarray(
                    diagram.pair(index).optimal_volume(
                        solver="PULP_CBC_CMD", solver_options={"msg": False}
                    ).boundary_points(), dtype=float
                )
                if points.ndim != 2 or points.shape[1] != 2 or len(points) == 0 or not np.isfinite(points).all():
                    raise ValueError("Invalid optimal-volume boundary in perturbation probe")
                boundary_sets.append(boundary_indices(points))
                centroids.append(points.mean(axis=0).tolist())
            return {
                "finite_h1": int(len(finite)),
                "top30_persistence": persistence.tolist(),
                "top_pair_boundary_indices": boundary_sets,
                "top_pair_centroids": centroids,
                "elapsed_seconds": time.perf_counter() - started,
                "pdgm_bytes": int(pdgm_path.stat().st_size),
            }


def compare(base, candidate):
    n = min(len(base["top30_persistence"]), len(candidate["top30_persistence"]))
    delta = np.abs(np.asarray(base["top30_persistence"][:n]) -
                   np.asarray(candidate["top30_persistence"][:n]))
    jaccard = []
    for left, right in zip(base["top_pair_boundary_indices"], candidate["top_pair_boundary_indices"]):
        a, b = set(left), set(right)
        jaccard.append(len(a & b) / len(a | b) if a or b else 1.0)
    centroid_delta = np.abs(
        np.asarray(base["top_pair_centroids"], dtype=float) -
        np.asarray(candidate["top_pair_centroids"], dtype=float)
    )
    return {
        "finite_h1_delta": int(candidate["finite_h1"] - base["finite_h1"]),
        "top30_pairs_compared": int(n),
        "top30_persistence_max_abs_delta": float(delta.max()) if n else None,
        "top30_persistence_mean_abs_delta": float(delta.mean()) if n else None,
        "top_pair_boundary_mean_jaccard": float(np.mean(jaccard)) if jaccard else None,
        "top_pair_centroid_time_max_abs_delta": float(centroid_delta[:, 0].max()) if len(centroid_delta) else None,
        "top_pair_centroid_amplitude_max_abs_delta": float(centroid_delta[:, 1].max()) if len(centroid_delta) else None,
    }


def run(path, scales, seeds, max_pairs):
    if not scales or not seeds or max_pairs < 1:
        raise ValueError("Scales/seeds must be nonempty and max_pairs positive")
    original, baseline = load_paper_cloud(path)
    gp = general_position_report(original, baseline)
    base = run_variant(original, max_pairs)
    variants = []
    baseline_mask = np.zeros(len(original), dtype=bool)
    baseline_mask[0::2] = True
    for scale in scales:
        if scale <= 0:
            raise ValueError("Perturbation scales must be positive; use the base case separately")
        for seed in seeds:
            rng = np.random.default_rng(seed)
            variant = original.copy()
            delta = rng.normal(0.0, scale, size=int(baseline_mask.sum()))
            variant[baseline_mask, 1] += delta
            candidate = run_variant(variant, max_pairs)
            variants.append({
                "scale": float(scale),
                "seed": int(seed),
                "max_abs_baseline_jitter": float(np.max(np.abs(delta))),
                "baseline_line_points_after_jitter": int(np.count_nonzero(variant[0::2, 1] == baseline)),
                **candidate,
                "difference_from_unperturbed": compare(base, candidate),
            })
    return {
        "scope": "one_local_real_ecg_general_position_sensitivity_only",
        "status": "exploratory_only_not_approved_for_paper_reproduction",
        "input_record_count": 1,
        "point_count": int(len(original)),
        "sampling_hz": 500,
        "baseline": baseline,
        "unperturbed_general_position_diagnostic": gp,
        "unperturbed": base,
        "perturbation_policy": "deterministic Gaussian amplitude jitter on inserted baseline points only; raw ECG points and time coordinates unchanged",
        "scales": [float(x) for x in scales],
        "seeds": [int(x) for x in seeds],
        "max_pairs": int(max_pairs),
        "variants": variants,
        "acceptance_thresholds_set": False,
        "promotion_decision": "none; all perturbation variants are explicit method deviations",
        "output_handling": "record-level derived metrics; keep local and do not commit to public Git",
        "versions": {x: importlib.metadata.version(x) for x in ("homcloud", "numpy", "scipy", "pulp", "pandas")},
        "limitations": [
            "breaking the baseline line is not a proof of full General Position",
            "rank-wise top-persistence comparison is not a full bottleneck-distance matching",
            "representative comparison is limited to the requested top pairs",
            "no QRS eligibility, R-wave, feature, classification or paper-metric evaluation",
            "the unperturbed cloud remains the exact paper-text baseline and is known to violate the documented condition",
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="Local official Lead-II CSV; identifier is not emitted")
    parser.add_argument("--scales", nargs="+", type=float, default=[1e-12, 1e-10, 1e-8])
    parser.add_argument("--seeds", nargs="+", type=int, default=[7, 11])
    parser.add_argument("--max-pairs", type=int, default=5)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.file, args.scales, args.seeds, args.max_pairs)
    value = json.dumps(result, indent=2) + "\n"
    args.output.write_text(value, encoding="utf-8")
    print(value)
