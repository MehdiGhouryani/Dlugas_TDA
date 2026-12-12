"""Exploratory General Position sensitivity probe for local official ECG records.

The exact paper-text cloud is preserved as the unperturbed baseline. Variants perturb
only inserted baseline-point amplitudes by deterministic, explicitly non-paper jitter.
Outputs contain derived geometry summaries only; keep the JSON local and never commit it.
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
from scipy.optimize import linear_sum_assignment


def load_paper_cloud(path):
    path = Path(path)
    header = pd.read_csv(path, nrows=0).columns
    matches = [column for column in header if str(column).strip().upper() == "II"]
    if len(matches) != 1:
        raise ValueError("Input must contain exactly one Lead-II column named II (ignoring case/space)")
    data = pd.read_csv(path, usecols=[matches[0]])[matches[0]].to_numpy(dtype=float)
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
        "scope": "inserted_baseline_line_only_not_a_full_general_position_test",
    }


def boundary_indices(points):
    x = np.asarray(points, dtype=float)[:, 0]
    indices = np.rint(x * 1000.0).astype(int) - 1
    if np.any(indices < 0) or np.any(indices >= 10000):
        raise ValueError("Boundary x-coordinate does not map to the 1 ms paper grid")
    return sorted(set(int(x) for x in indices))


def _representative_targets(reference_pairs, finite_indices, births, deaths):
    """Match a small reference set one-to-one to all candidate finite pairs or the diagonal."""
    if reference_pairs is None:
        raise ValueError("Reference pairs are required for cross-variant matching")
    if not reference_pairs:
        return []
    ref = np.asarray([[item["birth"], item["death"]] for item in reference_pairs], dtype=float)
    candidate = np.column_stack((births[finite_indices], deaths[finite_indices]))
    distances = np.max(np.abs(ref[:, None, :] - candidate[None, :, :]), axis=2)
    rows_count, candidate_count = distances.shape
    cost = np.full((rows_count, candidate_count + rows_count), np.inf, dtype=float)
    cost[:, :candidate_count] = distances
    diagonal_cost = (ref[:, 1] - ref[:, 0]) / 2.0
    cost[np.arange(rows_count), candidate_count + np.arange(rows_count)] = diagonal_cost
    rows, cols = linear_sum_assignment(cost)
    targets = []
    for row, col in zip(rows.tolist(), cols.tolist()):
        if col < candidate_count:
            index = int(finite_indices[col])
            targets.append({
                "reference_rank": int(row + 1),
                "pair_index": index,
                "birth": float(births[index]),
                "death": float(deaths[index]),
                "persistence": float(deaths[index] - births[index]),
                "birth_death_linf": float(distances[row, col]),
                "matched_to_diagonal": False,
            })
        else:
            targets.append({
                "reference_rank": int(row + 1),
                "pair_index": None,
                "birth": None,
                "death": None,
                "persistence": None,
                "birth_death_linf": float(diagonal_cost[row]),
                "matched_to_diagonal": True,
            })
    return targets


def _attach_representatives(diagram, targets, solver):
    for target in targets:
        if target["matched_to_diagonal"]:
            target["boundary_indices"] = None
            target["centroid"] = None
            continue
        points = np.asarray(
            diagram.pair(target["pair_index"]).optimal_volume(
                solver=solver, solver_options={"msg": False}
            ).boundary_points(),
            dtype=float,
        )
        if points.ndim != 2 or points.shape[1] != 2 or len(points) == 0 or not np.isfinite(points).all():
            raise ValueError("Invalid optimal-volume boundary in perturbation probe")
        target["boundary_indices"] = boundary_indices(points)
        target["centroid"] = points.mean(axis=0).tolist()


def run_variant(cloud, max_pairs, reference_pairs=None, solver="PULP_CBC_CMD"):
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
            top30 = order[:30]
            if reference_pairs is None:
                targets = [{
                    "reference_rank": int(rank),
                    "pair_index": int(index),
                    "birth": float(births[index]),
                    "death": float(deaths[index]),
                    "persistence": float(deaths[index] - births[index]),
                    "birth_death_linf": 0.0,
                    "matched_to_diagonal": False,
                } for rank, index in enumerate(order[:max_pairs], start=1)]
            else:
                targets = _representative_targets(reference_pairs, finite, births, deaths)
            _attach_representatives(diagram, targets, solver)
            finite_births = births[finite].copy()
            finite_deaths = deaths[finite].copy()
            return {
                "finite_h1": int(len(finite)),
                "top30_persistence": [float(deaths[i] - births[i]) for i in top30],
                "top_pair_records": targets,
                "_finite_births": finite_births,
                "_finite_deaths": finite_deaths,
                "elapsed_seconds": time.perf_counter() - started,
                "pdgm_bytes": int(pdgm_path.stat().st_size),
            }


def diagram_distances(base, candidate):
    base_pd = hc.PD.from_birth_death(1, base["_finite_births"], base["_finite_deaths"])
    candidate_pd = hc.PD.from_birth_death(
        1, candidate["_finite_births"], candidate["_finite_deaths"]
    )
    return {
        "bottleneck_linf": float(hc.distance.bottleneck(base_pd, candidate_pd, delta=1e-6)),
        "wasserstein_2_linf": float(
            hc.distance.wasserstein(base_pd, candidate_pd, power=2, internal_p=float("inf"), delta=1e-6)
        ),
    }


def compare(base, candidate):
    n = min(len(base["top30_persistence"]), len(candidate["top30_persistence"]))
    delta = np.abs(
        np.asarray(base["top30_persistence"][:n], dtype=float)
        - np.asarray(candidate["top30_persistence"][:n], dtype=float)
    )
    representative_jaccard = []
    centroid_time_delta = []
    centroid_amplitude_delta = []
    matched_pairs = 0
    for left, right in zip(base["top_pair_records"], candidate["top_pair_records"]):
        if right["matched_to_diagonal"]:
            continue
        matched_pairs += 1
        a, b = set(left["boundary_indices"]), set(right["boundary_indices"])
        representative_jaccard.append(len(a & b) / len(a | b) if a or b else 1.0)
        centroid_time_delta.append(abs(left["centroid"][0] - right["centroid"][0]))
        centroid_amplitude_delta.append(abs(left["centroid"][1] - right["centroid"][1]))
    result = {
        **diagram_distances(base, candidate),
        "finite_h1_delta": int(candidate["finite_h1"] - base["finite_h1"]),
        "top30_pairs_compared": int(n),
        "top30_persistence_rankwise_max_abs_delta": float(delta.max()) if n else None,
        "top30_persistence_rankwise_mean_abs_delta": float(delta.mean()) if n else None,
        "representative_match_method": "one-sided minimum-Linf birth-death assignment for baseline top pairs; diagonal option; not the full bottleneck matching",
        "top_pairs_requested": int(len(base["top_pair_records"])),
        "top_pairs_matched_to_finite_candidate": int(matched_pairs),
        "top_pair_boundary_mean_jaccard": float(np.mean(representative_jaccard)) if representative_jaccard else None,
        "top_pair_centroid_time_max_abs_delta": float(max(centroid_time_delta)) if centroid_time_delta else None,
        "top_pair_centroid_amplitude_max_abs_delta": float(max(centroid_amplitude_delta)) if centroid_amplitude_delta else None,
    }
    return result


def _public_variant_result(result):
    return {key: value for key, value in result.items() if not key.startswith("_")}


def run(paths, scales, seeds, max_pairs, solver="PULP_CBC_CMD"):
    if isinstance(paths, (str, Path)):
        paths = [paths]
    paths = [Path(path) for path in paths]
    if not paths:
        raise ValueError("At least one ECG file is required")
    resolved = [path.resolve() for path in paths]
    if len(set(resolved)) != len(resolved):
        raise ValueError("Duplicate input files are not allowed")
    if not scales or not seeds or type(max_pairs) is not int or max_pairs < 1:
        raise ValueError("Scales/seeds must be nonempty and max_pairs a positive integer")
    if any(scale <= 0 or not np.isfinite(scale) for scale in scales):
        raise ValueError("Perturbation scales must be finite and positive; use the base case separately")
    if any(type(seed) is not int for seed in seeds):
        raise ValueError("Seeds must be integers")
    records = []
    for input_index, path in enumerate(paths, start=1):
        original, baseline = load_paper_cloud(path)
        gp = general_position_report(original, baseline)
        base = run_variant(original, max_pairs, solver=solver)
        variants = []
        baseline_mask = np.zeros(len(original), dtype=bool)
        baseline_mask[0::2] = True
        for scale in scales:
            for seed in seeds:
                rng = np.random.default_rng(np.random.SeedSequence([seed, input_index]))
                variant = original.copy()
                delta = rng.normal(0.0, scale, size=int(baseline_mask.sum()))
                variant[baseline_mask, 1] += delta
                candidate = run_variant(
                    variant, max_pairs, reference_pairs=base["top_pair_records"], solver=solver
                )
                variants.append({
                    "scale": float(scale),
                    "seed": int(seed),
                    "max_abs_baseline_jitter": float(np.max(np.abs(delta))),
                    "baseline_line_points_after_jitter": int(np.count_nonzero(variant[0::2, 1] == baseline)),
                    **_public_variant_result(candidate),
                    "difference_from_unperturbed": compare(base, candidate),
                })
        records.append({
            "input_index": int(input_index),
            "point_count": int(len(original)),
            "sampling_hz": 500,
            "baseline": baseline,
            "unperturbed_general_position_diagnostic": gp,
            "unperturbed": _public_variant_result(base),
            "variants": variants,
        })
    return {
        "scope": "multi_record_real_ecg_general_position_sensitivity_only",
        "status": "exploratory_only_not_approved_for_paper_reproduction",
        "input_record_count": int(len(records)),
        "records": records,
        "perturbation_policy": "deterministic Gaussian amplitude jitter on inserted baseline points only; raw ECG points and time coordinates unchanged",
        "diagram_metrics": ["HomCloud bottleneck L-infinity distance", "HomCloud 2-Wasserstein distance with L-infinity ground metric"],
        "representative_matching": "one-sided minimum-Linf birth-death assignment for baseline top pairs, with diagonal option; separate from full bottleneck matching",
        "scales": [float(x) for x in scales],
        "seeds": [int(x) for x in seeds],
        "max_pairs": int(max_pairs),
        "acceptance_thresholds_set": False,
        "promotion_decision": "none; all perturbation variants are explicit method deviations",
        "output_handling": "record-level derived metrics; keep local and do not commit to public Git",
        "versions": {x: importlib.metadata.version(x) for x in ("homcloud", "numpy", "scipy", "pulp", "pandas")},
        "limitations": [
            "breaking the baseline line is not a proof of full General Position",
            "the unperturbed cloud remains the exact paper-text baseline and is known to violate the documented condition",
            "only the baseline top pairs are followed for representative stability; this is not a full representative matching",
            "no QRS eligibility, R-wave, feature, classification or paper-metric evaluation",
            "no perturbation is approved for the paper reproduction protocol",
        ],
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+", help="One or more local official Lead-II CSVs; paths are not emitted")
    parser.add_argument("--scales", nargs="+", type=float, default=[1e-12, 1e-10, 1e-8])
    parser.add_argument("--seeds", nargs="+", type=int, default=[7, 11])
    parser.add_argument("--max-pairs", type=int, default=5)
    parser.add_argument("--solver", default="PULP_CBC_CMD")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.files, args.scales, args.seeds, args.max_pairs, args.solver)
    value = json.dumps(result, indent=2) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(value, encoding="utf-8")
    print(value)
