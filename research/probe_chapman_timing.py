"""Paired Chapman marker coverage, without reference labels or feature promotion."""
import argparse
from collections import Counter
import importlib.metadata
import json
from pathlib import Path
import tempfile
import zipfile

import numpy as np


def timing_status(onsets, peaks):
    """A complete assignment requires one onset before each peak in its beat."""
    q, r = (np.asarray(x, dtype=float) for x in (onsets, peaks))
    if any(x.ndim != 1 or not np.isfinite(x).all() or np.any(np.diff(x) <= 0)
           or np.any(x < 0) or np.any(x > 10) for x in (q, r)):
        return 'invalid_time'
    if len(q) != len(r) or len(r) < 2:
        return 'incomplete'
    if np.any(q > r) or np.any(q[1:] <= r[:-1]):
        return 'misaligned'
    return 'aligned'


def representation(raw_uv, mode):
    from scipy.signal import resample_poly
    raw = np.asarray(raw_uv, dtype=float)
    if raw.shape != (5000,) or not np.isfinite(raw).all() or np.ptp(raw) == 0:
        raise ValueError('Expected a nonconstant 500 Hz Lead II')
    if mode == 'raw500':
        return raw / 1000, 500, 0.
    if mode == 'poly250':
        return resample_poly(raw / 1000, 1, 2), 250, 0.
    if mode == 'interleaved1000':
        # Invert min-max scaling for WFDB calibration, preserve median and grid.
        points = np.full(10000, np.median(raw))
        points[1::2] = raw
        # Raw sample zero occurs at interleaved index 1. Compare on raw time.
        return points / 1000, 1000, -.001
    raise ValueError('Unknown signal mode')


def notebook_scope():
    nb = json.loads((Path(__file__).resolve().parents[1]/'notebooks/DLUGAS_ECG_TDA_REPRODUCTION.ipynb').read_text())
    scope = {'__name__': 'research'}
    for cell in nb['cells']:
        if cell['cell_type'] == 'code':
            source = ''.join(cell['source']).replace('\nmain(CONFIG)\n', '\n')
            exec(compile(source, '<notebook>', 'exec'), scope)
    return scope


def run(official, binaries):
    import neurokit2 as nk
    import wfdb
    from probe_wqrs_qtdb import run_detector, hash_file
    ns = notebook_scope()
    folder = Path(official)
    archive = folder/'ECGData.zip'
    workbook = folder/'Diagnostics.xlsx'
    ns['verify_official_ecg_archive'](archive)
    ns['verify_official_diagnostics'](workbook)
    frame = ns['read_diagnostics'](workbook)
    if len(frame) != 10646:
        raise ValueError('Expected the complete previously audited Chapman workbook')
    sample = np.random.default_rng(2024).choice(len(frame), size=100, replace=False)
    results = {}
    totals = Counter()
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(archive) as z:
        index = ns['zip_csv_index'](z)
        for pos in sample:
            row = frame.iloc[pos]
            raw = ns['load_lead_ii'](archive, zip_member=index[row.record_id], zip_archive=z)
            clean = nk.ecg_clean(raw, sampling_rate=500, method='neurokit')
            peaks = nk.ecg_peaks(clean, sampling_rate=500, method='neurokit')[1]['ECG_R_Peaks']
            waves = nk.ecg_delineate(clean, peaks, sampling_rate=500, method='dwt')[1]
            r = np.asarray(peaks)/500
            dwt = np.asarray(waves['ECG_R_Onsets'], dtype=float)/500
            candidates = {'DWT': dwt[np.isfinite(dwt)]}
            for mode in ('raw500', 'poly250', 'interleaved1000'):
                mv, fs, offset = representation(raw, mode)
                data = np.rint(mv * 1000)
                if np.max(np.abs(data)) > 32767:
                    raise ValueError('Exceeds signed 16-bit calibrated range')
                wfdb.wrsamp('signal', fs, ['mV'], ['II'], d_signal=data[:, None].astype('int64'),
                            fmt=['16'], adc_gain=[1000], baseline=[0], write_dir=tmp)
                for label, binary in binaries.items():
                    (Path(tmp)/'signal.wqrs').unlink(missing_ok=True)
                    q = run_detector(binary, Path(tmp)/'signal', mains_hz=50)
                    candidates[label+'_'+mode] = q + offset
            totals['records'] += 1
            totals['peaks'] += len(r)
            baseline = timing_status(candidates['DWT'], r) == 'aligned'
            for key, q in candidates.items():
                status = timing_status(q, r)
                stats = results.setdefault(key, dict(status=Counter(), paired=Counter(),
                                                      by_rhythm={}, onsets=0, within_150ms=0))
                stats['onsets'] += len(q)
                stats['status'][status] += 1
                stats['by_rhythm'].setdefault(row.Rhythm, Counter())[status] += 1
                aligned = status == 'aligned'
                stats['paired'][('both' if baseline else 'candidate_only') if aligned
                                else ('DWT_only' if baseline else 'neither')] += 1
                stats['within_150ms'] += int(aligned and np.all(r-q <= .1500000001))
    return dict(scope='engineering_alignment_only_no_expert_reference', seed=2024,
                sampling='100 workbook positions without replacement, all physical QC passed',
                counts=totals, modes=results, mains_hz=50, minimum_threshold_uv=100,
                peak_source='NeuroKit default Lead II raw 500 Hz, no correction',
                binary_sha256={k:hash_file(v) for k,v in binaries.items()},
                versions={k:importlib.metadata.version(k) for k in
                          ('wfdb','numpy','pandas','neurokit2','PyWavelets','scipy')})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('official','wqrs','v2','v3','output'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    report = run(args.official, {'WQRS2010':args.wqrs, 'paper_v2':args.v2, 'replay_v3':args.v3})
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True)+'\n')
