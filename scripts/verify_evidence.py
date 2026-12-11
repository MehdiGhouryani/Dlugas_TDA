"""Read a local audit ZIP and emit only aggregate verification statistics.

Never uploads the input or emits patient/ECG filenames or per-record diagnostics.
This verifies the audit documents, NOT the absent original runtime artifact.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import statistics
import zipfile

MASTER = 'DLUGAS_FULL_REPRODUCTION_MASTER_v3_5.md'
AUDIT = 'DLUGAS_KAGGLE_VERSION18_ARTIFACT_AUDIT_v1_1.md'
RECORDS = 'DLUGAS_V18_RECORD_LEVEL_AUDIT.csv'
INTEGRITY = 'DLUGAS_V18_ARTIFACT_INTEGRITY.json'
SUMS = 'DLUGAS_V18_AUDIT_SHA256SUMS.txt'
EXPECTED = {MASTER, AUDIT, RECORDS, INTEGRITY, SUMS}


def verify(bundle):
    with zipfile.ZipFile(bundle) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or set(names) != EXPECTED:
            raise ValueError('Unexpected or duplicate audit ZIP entries')
        # Bound memory use and read through ZipFile for CRC verification.
        if any(i.file_size > 20_000_000 for i in archive.infolist()):
            raise ValueError('Oversized audit member')
        data = {name: archive.read(name) for name in EXPECTED}
    seen = set()
    for line in data[SUMS].decode().splitlines():
        digest, name = line.split(maxsplit=1)
        if name not in EXPECTED - {SUMS} or name in seen:
            raise ValueError('Unexpected or duplicate checksum target')
        if digest != hashlib.sha256(data[name]).hexdigest():
            raise ValueError('Audit document checksum mismatch')
        seen.add(name)
    if seen != EXPECTED - {SUMS}:
        raise ValueError('Incomplete checksum coverage')
    rows = list(csv.DictReader(io.StringIO(data[RECORDS].decode())))
    original = json.loads(data[INTEGRITY])
    if len(rows) != original['records_tda_success'] or len({r['FileName'] for r in rows}) != len(rows):
        raise ValueError('Pilot row count or identity uniqueness mismatch')
    numbers = lambda key: [float(row[key]) for row in rows]
    h1, calls = int(sum(numbers('H1_Finite'))), int(sum(numbers('Volume_Calls')))
    if (h1, calls) != (original['h1_finite_total'], original['volume_calls']):
        raise ValueError('CSV totals disagree with integrity summary')
    total, volume = sum(numbers('Total_s')), sum(numbers('Volume_s'))
    return {
        'scope': 'local_audit_documents_only_aggregate_output',
        'original_artifact_independently_verified': False,
        'verified_sha256_files': len(seen),
        'records': len(rows), 'h1_finite': h1, 'volume_calls': calls,
        'lp_call_reduction_fraction': 1 - calls / h1,
        'sum_record_s': total, 'median_record_s': statistics.median(numbers('Total_s')),
        'volume_time_fraction': volume / total,
        'qrs_r_count_mismatches': sum(int(r['QRS_minus_R']) != 0 for r in rows),
        'qrs_first_at_0_001_s': sum(float(r['QRS_First_s']) == .001 for r in rows),
        'insufficient_top30_record_count': sum(int(r['Eligible_Cycles']) < 30 for r in rows),
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, required=True, help='Local private audit ZIP; never uploaded')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    summary = json.dumps(verify(args.bundle), indent=2)
    if args.output:
        args.output.write_text(summary + '\n')
    print(summary)
