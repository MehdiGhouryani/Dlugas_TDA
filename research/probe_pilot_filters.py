"""Compare two amplitude policies on the existing balanced DWT pilot manifest."""
import argparse
import json
from pathlib import Path
import tempfile

from research.probe_chapman_timing import notebook_scope


def run(manifest):
    ns = notebook_scope()
    rows, total = ns['batch_rows'](manifest, 0, 10)
    if total != 10 or sorted(r['raw_rhythm'] for r in rows) != ['AFIB']*5+['SR']*5:
        raise ValueError('Expected five AFIB and five SR pilot records')
    ns['verify_official_ecg_archive'](rows[0]['signal_path'])
    signals, markers = ns['load_pilot_signals'](manifest)
    items = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, (raw, (qrs, peaks, _)) in enumerate(zip(signals, markers, strict=True)):
            folder = Path(tmp)/str(i)
            baseline = ns['preprocess_ecg'](raw)[1]
            cycles = ns['stress_candidates']((baseline, raw, qrs, peaks), folder)
            pairs = ns['paired_filter_features'](cycles, baseline, qrs, peaks, folder/'ordered.pdgm')
            _, coverage = ns['stress_filter_counts'](cycles, baseline, qrs[-1])
            items.append(dict(pairs=pairs, coverage=coverage, rhythm=rows[i]['raw_rhythm']))
    return ns['summarize_filter_pairs'](items)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(run(args.manifest), indent=2, sort_keys=True)+'\n')
