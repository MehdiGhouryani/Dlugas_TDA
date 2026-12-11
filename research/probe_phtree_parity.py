"""Synthetic feasibility probe, NOT real-ECG validation or production backend.

Use HomCloud 5.4.0 and PuLP 2.9.0 with CBC available. All PH pairs are checked,
not a nearest-neighbour lookup that could confuse tied birth/death values.
"""
import argparse
import importlib.metadata
import json
from pathlib import Path
import platform
import tempfile
import time
import numpy as np
import homcloud.interface as hc
import pulp


def canonical(points):
    return sorted(set(tuple(float(x) for x in p) for p in points))


def clouds():
    rng = np.random.default_rng(20261211)
    yield 'random_80', rng.random((80, 2))
    t = np.arange(1, 201) / 100
    signal = np.sin(2 * np.pi * 1.3 * t) + .2 * np.sin(2 * np.pi * 5.1 * t)
    signal = (signal - signal.min()) / np.ptp(signal)
    amplitude = np.empty(400)
    amplitude[0::2] = np.median(signal)
    amplitude[1::2] = signal
    cloud = np.column_stack((np.arange(1, 401) / 200, amplitude))
    yield 'interleaved_400_synthetic', cloud
    yield 'interleaved_400_jitter_1e-9', cloud + rng.normal(0, 1e-9, cloud.shape)


def run_probe():
    result = {
        'scope': 'synthetic_feasibility_only',
        'real_ecg_validation': False,
        'production_backend_changed': False,
        'python': platform.python_version(),
        'versions': {name: importlib.metadata.version(name) for name in
                     ['homcloud', 'numpy', 'scipy', 'pulp']},
        'solver': 'PULP_CBC_CMD', 'cases': [],
    }
    for name, cloud in clouds():
        with tempfile.TemporaryDirectory() as tmp:
            start = time.perf_counter()
            pdlist = hc.PDList.from_alpha_filtration(
                cloud, no_squared=True, save_boundary_map=True,
                save_phtrees=True, save_to=str(Path(tmp) / 'cloud.pdgm'))
            pd = pdlist.dth_diagram(1)
            alpha_s = time.perf_counter() - start
            pairs = [pd.pair(i) for i in range(len(pd.births))
                     if np.isfinite(pd.births[i]) and np.isfinite(pd.deaths[i])]
            if not pairs:
                raise RuntimeError(f'No finite H1 pairs for {name}: refusing a vacuous PASS')
            start = time.perf_counter()
            trees = pd.load_phtrees()
            nodes = {node.death_index: node for node in trees.all_nodes}
            tree_boundaries = []
            for pair in pairs:
                node = nodes[pair.death_index]
                assert node.birth_index == pair.birth_index
                assert node.birth_time() == pair.birth_time()
                assert node.death_time() == pair.death_time()
                tree_boundaries.append(canonical(node.boundary_points()))
            tree_s = time.perf_counter() - start
            start = time.perf_counter()
            mismatches = []
            for index, pair in enumerate(pairs):
                volume = pair.optimal_volume(solver='PULP_CBC_CMD', solver_options={'msg': False})
                if canonical(volume.boundary_points()) != tree_boundaries[index]:
                    mismatches.append(index)
            lp_s = time.perf_counter() - start
            api_helper_error = None
            try:
                trees.nodes_of(pairs[:1])
            except Exception as error:
                api_helper_error = {'type': type(error).__name__, 'message': str(error)}
            result['cases'].append({
                'name': name, 'points': len(cloud), 'finite_pairs': len(pairs),
                'alpha_s': alpha_s, 'tree_load_and_boundaries_s': tree_s,
                'lp_boundaries_s': lp_s, 'boundary_mismatches': mismatches,
                'all_pairs_matched': not mismatches,
                'nodes_of_helper_error': api_helper_error,
            })
            pdlist.close()
    result['all_synthetic_pairs_matched'] = all(c['all_pairs_matched'] for c in result['cases'])
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = run_probe()
    rendered = json.dumps(result, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + '\n')
    print(rendered)
    raise SystemExit(0 if result['all_synthetic_pairs_matched'] else 1)
