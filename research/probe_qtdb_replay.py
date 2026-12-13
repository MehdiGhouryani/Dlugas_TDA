"""Paired ten-second QRS-onset comparison on QTDB expert q1c annotations."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
import tempfile

import numpy as np

TOLERANCES = (20, 40, 50, 60, 150)


def errors_ms(ref, pred, tolerance):
    """Maximize matched count then minimize total absolute timing error."""
    from scipy.optimize import linear_sum_assignment
    ref, pred = (np.asarray(x, dtype=float) for x in (ref, pred))
    if any(x.ndim != 1 or not np.isfinite(x).all() or np.any(np.diff(x) <= 0)
           for x in (ref, pred)) or tolerance <= 0:
        raise ValueError('Expected ordered distinct event series and positive tolerance')
    delta = np.round((pred[None, :] - ref[:, None])*1000, 8)
    penalty = (len(ref)+1)*tolerance
    cost = np.full((len(ref), len(pred)+len(ref)), float(penalty))
    cost[:, :len(pred)] = np.where(abs(delta) <= tolerance, abs(delta), 2*penalty)
    rows, cols = linear_sum_assignment(cost)
    return [float(delta[i, j]) for i, j in zip(rows, cols) if j < len(pred)]


def process(job):
    import neurokit2 as nk
    import wfdb
    from scipy.signal import resample_poly
    from run_qtdb_onset_benchmark import manual_qrs_onsets_by_channel
    from probe_wqrs_short_windows import segments
    from probe_wqrs_qtdb import run_detector
    path, binaries = job
    rec = wfdb.rdrecord(str(path))
    if rec.fs != 250:
        raise ValueError('Unexpected QTDB rate')
    groups = manual_qrs_onsets_by_channel(wfdb.rdann(str(path), 'q1c'), rec.fs, rec.n_sig)
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        for ch, manual in groups.items():
            if rec.units[ch] != 'mV':
                raise ValueError('Expected mV')
            for start in segments(manual, rec.sig_len/250):
                ref = manual[(manual >= start) & (manual < start+10)]-start
                signal = rec.p_signal[int(start*250):int(start*250)+2500, ch]
                if not np.isfinite(signal).all() or not np.ptp(signal):
                    raise ValueError('Invalid QTDB window')
                doubled = resample_poly(signal, 2, 1)
                predictions = {}
                for label, fs, values in [('250', 250, signal), ('500', 500, doubled),
                                          ('500_to_250', 250, resample_poly(doubled, 1, 2))]:
                    digital = np.rint(values*1000)
                    if np.max(abs(digital)) > 32767:
                        raise ValueError('Out of 16-bit range')
                    wfdb.wrsamp('window', fs, ['mV'], ['ECG'], d_signal=digital[:,None].astype('int64'),
                                fmt=['16'], adc_gain=[1000], baseline=[0], write_dir=tmp)
                    for name, binary in binaries.items():
                        (Path(tmp)/'window.wqrs').unlink(missing_ok=True)
                        onsets = run_detector(binary, Path(tmp)/'window', mains_hz=50)
                        predictions[f'{name}_{label}'] = onsets[(onsets >= 0) & (onsets < 10)]
                failure = None
                try:
                    clean = nk.ecg_clean(doubled*1000, sampling_rate=500, method='neurokit')
                    r = nk.ecg_peaks(clean, sampling_rate=500, method='neurokit')[1]['ECG_R_Peaks']
                    waves = nk.ecg_delineate(clean, r, sampling_rate=500, method='dwt')[1]
                    q = np.asarray(waves['ECG_R_Onsets'], float)
                    predictions['DWT_500'] = np.unique(q[np.isfinite(q) & (q >= 0) & (q < 5000)])/500
                except (ValueError, IndexError, ZeroDivisionError) as exc:
                    failure = type(exc).__name__
                    predictions['DWT_500'] = []
                results.append((len(ref), failure, {
                    name: {t: errors_ms(ref, pred, t) for t in TOLERANCES}
                    for name, pred in predictions.items()}))
    return results


def summarize(records):
    errors = defaultdict(lambda: defaultdict(list))
    failures = Counter()
    windows = refs = used = 0
    for rows in records:
        used += int(bool(rows))
        for count, failure, methods in rows:
            windows += 1
            refs += count
            if failure:
                failures[failure] += 1
            for name, scores in methods.items():
                for t, values in scores.items():
                    errors[name][t].extend(values)
    if not refs:
        raise ValueError('No eligible manual onsets')
    modes = {}
    for name, series in errors.items():
        modes[name] = {}
        for tolerance, data in series.items():
            err = np.asarray(data)
            modes[name][str(tolerance)] = dict(
                matched=len(data), fraction=len(data)/refs,
                median_signed_ms=float(np.median(err)) if data else None,
                median_abs_ms=float(np.median(abs(err))) if data else None,
                p90_abs_ms=float(np.percentile(abs(err), 90)) if data else None)
    return dict(records_processed=len(records), records_with_windows=used, windows=windows,
                expert_onsets=refs, DWT_failed_windows=dict(failures), modes_by_tolerance_ms=modes)


if __name__ == '__main__':
    import importlib.metadata
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('qtdb', 'wqrs', 'v3', 'output'):
        parser.add_argument('--'+key, type=Path, required=True)
    args = parser.parse_args()
    names = (args.qtdb/'RECORDS').read_text().split()
    if len(names) != 105 or len(set(names)) != 105:
        raise ValueError('Expected 105 QTDB records')
    binaries = dict(WQRS2010=args.wqrs, replay_v3=args.v3)
    with ProcessPoolExecutor(max_workers=3) as pool:
        report = summarize(list(pool.map(process, [(args.qtdb/n, binaries) for n in names])))
    report.update(scope='QTDB selected manual q1c onsets only; no Chapman or R-peak validation',
                  binary_sha256={k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in binaries.items()},
                  versions={k:importlib.metadata.version(k) for k in
                            ('wfdb','neurokit2','numpy','scipy','PyWavelets')})
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True)+'\n')
