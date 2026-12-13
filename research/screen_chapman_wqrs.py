"""Full Chapman timing coverage on calibrated Lead II. No TDA or classifier."""
import argparse
import hashlib
import os
import subprocess
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import importlib.metadata
import json
from pathlib import Path
import tempfile
import zipfile
import numpy as np

from research.probe_chapman_timing import notebook_scope, representation, timing_status


def classify(q, r):
    status = timing_status(q, r)
    if status != 'aligned':
        return status
    return 'aligned_150ms' if np.all(r-q <= .1500000001) else 'aligned_long_gap'


def detect_onsets(raw, binary, reader, tmp):
    mv, fs, _ = representation(raw, 'poly250')
    data = np.rint(mv*1000)
    if np.max(np.abs(data)) > 32767:
        raise ValueError('Exceeds signed 16-bit range')
    data.astype('<i2').tofile(Path(tmp)/'signal.dat')
    (Path(tmp)/'signal.hea').write_text(
        f'signal 1 {fs} {len(data)}\nsignal.dat 16 1000(0)/mV 16 0 {int(data[0])} {int(data.sum())%65536} 0 II\n')
    (Path(tmp)/'signal.wqrs').unlink(missing_ok=True)
    opts = dict(cwd=tmp, env=dict(os.environ, WFDB='.'), check=True,
                capture_output=True, text=True, timeout=30)
    subprocess.run([binary, '-r', 'signal', '-s', '0', '-p', '50', '-m', '100'], **opts)
    result = subprocess.run([reader, '-r', 'signal', '-a', 'wqrs'], **opts)
    q = np.asarray([int(line.split()[1]) for line in result.stdout.splitlines()])/fs
    return q


def chunk(job):
    import neurokit2 as nk
    archive, binary, reader, rows = job
    ns = notebook_scope()
    output = []
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(archive) as z:
        for i, rhythm, member, count in rows:
            raw = ns['load_lead_ii'](archive, zip_member=member, zip_archive=z)
            clean = nk.ecg_clean(raw, sampling_rate=500, method='neurokit')
            r = np.asarray(nk.ecg_peaks(clean, sampling_rate=500, method='neurokit')[1]['ECG_R_Peaks'])/500
            q = detect_onsets(raw, binary, reader, tmp)
            output.append((i, rhythm, classify(q,r), len(q), len(r), count))
    return output


def summarize(rows):
    by = defaultdict(Counter)
    counts = Counter()
    nq = nr = 0
    for _, code, status, q, r, count in rows:
        counts[status] += 1
        by[code][status] += 1
        nq += q
        nr += r
    agreement = {}
    for name, col in [('wqrs', 3), ('neurokit', 4)]:
        error = [abs(row[col]-row[5]) for row in rows]
        agreement[name] = dict(exact=error.count(0), within_one=sum(x<=1 for x in error),
                               mean_absolute_difference=float(np.mean(error)))
    return dict(qrs_count_comparison=agreement, records=len(rows), onsets=nq, peaks=nr, status=dict(counts),
                aligned=counts['aligned_150ms']+counts['aligned_long_gap'],
                rhythm_counts={k:dict(v) for k,v in by.items()})


def run(folder, binary, reader):
    import pandas as pd
    ns = notebook_scope()
    archive, workbook = folder/'ECGData.zip', folder/'Diagnostics.xlsx'
    ns['verify_official_ecg_archive'](archive)
    ns['verify_official_diagnostics'](workbook)
    frame = ns['read_diagnostics'](workbook)
    counts = pd.read_excel(workbook, usecols=['QRSCount']).QRSCount
    if not np.isfinite(counts).all() or (counts != counts.astype(int)).any():
        raise ValueError('Invalid workbook counts')
    with zipfile.ZipFile(archive) as z:
        index = ns['zip_csv_index'](z)
        jobs = [(i, row.Rhythm, index[row.record_id].filename, int(counts.iloc[i])) for i, row in enumerate(frame.itertuples())]
    if len(jobs) != 10646:
        raise ValueError('Unexpected cohort')
    rows = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for batch in pool.map(chunk, [(archive, binary.resolve(), reader.resolve(), jobs[i:i+250]) for i in range(0,len(jobs),250)]):
            rows.extend(batch)
            print(len(rows), flush=True)
    if [row[0] for row in rows] != list(range(len(jobs))):
        raise ValueError('Incomplete or repeated records')
    sample = np.random.default_rng(2024).choice(len(rows), 100, replace=False)
    return dict(scope='Chapman timing coverage only, no expert reference',
                detector='WQRS 2010 poly250, 50 Hz mains, 100 uV; NeuroKit peaks at 500 Hz',
                binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(), cohort=summarize(rows),
                seed_2024_check=summarize([rows[i] for i in sample]),
                versions={p:importlib.metadata.version(p) for p in ('numpy','scipy','neurokit2','pandas')})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('official','binary','reader','output'):
        parser.add_argument('--'+key, required=True, type=Path)
    args = parser.parse_args()
    result = run(args.official, args.binary, args.reader)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
