"""Isolate the downstream effect of changing only the QRS onset detector."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import tempfile

import numpy as np

from research.screen_chapman_wqrs import classify, detect_onsets, notebook_scope


def compare_cycles(left, right, onsets_a, onsets_b):
    # Pair indices identify the same simplex pair on this shared diagram only.
    a, b = (item['cycles'] for item in (left, right))
    lookup = {c['index']: c for c in a}
    common = [c for c in b if c['index'] in lookup]
    shifts = [abs(c['x'] - lookup[c['index']]['x'])*1000 for c in common]
    switches = sum(int(np.searchsorted(onsets_a, lookup[c['index']]['T'], side='right')
                       != np.searchsorted(onsets_b, c['T'], side='right')) for c in common)
    return shifts, switches, [c['index'] for c in a] == [c['index'] for c in b]


def run(manifest, cache, binary, reader, canonical=False):
    ns = notebook_scope()
    rows, _, _ = ns['batch_rows'](manifest, 0, 10, return_metadata=True)
    ns['verify_official_ecg_archive'](rows[0]['signal_path'])
    signals, markers = ns['load_pilot_signals'](manifest)
    statuses = Counter()
    shifts = []
    switched = same_order = compared = changed = total = 0
    with tempfile.TemporaryDirectory() as tmp:
        for raw, (dwt, peaks, _) in zip(signals, markers, strict=True):
            candidate = detect_onsets(raw, binary.resolve(), reader.resolve(), tmp)
            status = classify(candidate, peaks)
            statuses[status] += 1
            if status not in ('aligned_150ms', 'aligned_long_gap'):
                continue
            if canonical:
                cloud, baseline = ns['preprocess_ecg'](raw)
                path = Path(tmp)/'canonical.pdgm'
                ns['canonical_alpha_diagram'](cloud, path)
            else:
                path, baseline, _, _ = ns['cached_geometry'](raw, 500, cache)
            a, b = [ns['_tree_probe_cycles'](path, baseline, q) for q in (dwt, candidate)]
            delta, switches, identical = compare_cycles(a, b, dwt, candidate)
            switched += switches
            compared += 1
            shifts.extend(delta)
            same_order += int(identical)
            for n in range(5, 31):
                pair = [ns['feature_row'](item, n, peaks, 'raw_centroid_TA') for item in (a, b)]
                if any(row['status'] != 'ok' for row in pair):
                    continue
                x, y = (row['features'] for row in pair)
                total += 1
                changed += int(any(abs(x[k]-y[k]) > 1e-12 for k in x))
    return dict(scope='DWT-selected pilot, WQRS poly250 vs DWT, fixed NeuroKit peaks and PH-tree',
                geometry='alpha_dimension_vertex_ids_v1' if canonical else 'default',
                binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
                records=len(signals), wqrs_status=dict(statuses), compared=compared,
                identical_order=same_order, common_cycles=len(shifts), changed_next_beat_index=switched,
                median_abs_x_shift_ms=float(np.median(shifts)) if shifts else None,
                max_abs_x_shift_ms=max(shifts, default=None),
                comparable_rows=total, changed_rows=changed, promotion_decision='none')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('manifest', 'cache', 'binary', 'reader', 'output'):
        parser.add_argument('--'+key, required=True, type=Path)
    parser.add_argument('--canonical', action='store_true', help='Use fresh vertex-ordered diagrams')
    args = parser.parse_args()
    result = run(args.manifest, args.cache, args.binary, args.reader, args.canonical)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
