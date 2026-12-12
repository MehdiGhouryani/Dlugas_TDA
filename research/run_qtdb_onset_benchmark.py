"""Independent, channel-aware QTDB q1c QRS-onset validation.

This protocol is intentionally separate from the historical three-record probe.
It downloads the full QTDB v1.0.0 cohort, uses only records with q1c expert
waveform annotations, follows each annotation's channel field, and compares
the pinned WFDB 2010 WQRS source with paper-text v1 and v2 candidates.

Because q1c marks selected beats only, this script reports onset coverage and
timing errors. It does not claim PPV, specificity, or a full-beat false-positive
rate. No arbitrary amplitude normalization or resampling is applied: native
signal calibration and 250 Hz timebase are preserved.
"""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import subprocess
import tempfile

import numpy as np
import wfdb

BEAT_SYMBOLS = {
    "N", "L", "R", "B", "A", "a", "J", "S", "V", "r", "F", "e", "j",
    "n", "E", "/", "f", "Q", "?",
}
TOLERANCES_SECONDS = (0.02, 0.04, 0.06, 0.15)
DETECTOR_SOURCE_COMMIT = "dab2ba403d46648fa314667c9b5400daa0d77ff4"


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def annotation_seconds(annotation, record_fs):
    fs = annotation.fs if annotation.fs is not None else record_fs
    if fs is None or fs <= 0:
        raise ValueError("Annotation sampling frequency is unavailable")
    return np.asarray(annotation.sample, dtype=float) / float(fs)


def manual_qrs_onsets_by_channel(annotation, record_fs, signal_count):
    """Extract explicit q1c '(' -> beat-symbol pairs, retaining WFDB chan."""
    ann_fs = annotation.fs if annotation.fs is not None else record_fs
    if ann_fs is None or ann_fs <= 0:
        raise ValueError("Annotation sampling frequency is unavailable")
    samples = np.asarray(annotation.sample, dtype=np.int64)
    symbols = list(annotation.symbol)
    raw_channels = getattr(annotation, "chan", None)
    channels = (
        np.zeros(len(samples), dtype=np.int64)
        if raw_channels is None
        else np.asarray(raw_channels, dtype=np.int64)
    )
    if len(samples) != len(symbols) or len(channels) != len(samples):
        raise ValueError("q1c sample/symbol/channel arrays have inconsistent lengths")

    grouped = {}
    for i in range(len(samples) - 1):
        if symbols[i] != "(" or symbols[i + 1] not in BEAT_SYMBOLS:
            continue
        if channels[i] != channels[i + 1]:
            continue
        channel = int(channels[i])
        if channel < 0 or channel >= signal_count:
            raise ValueError(f"q1c annotation channel {channel} is outside 0..{signal_count - 1}")
        delta = (int(samples[i + 1]) - int(samples[i])) / float(ann_fs)
        if 0 <= delta <= 0.25:
            grouped.setdefault(channel, []).append(float(samples[i]) / float(ann_fs))

    return {
        channel: np.asarray(sorted(times), dtype=float)
        for channel, times in grouped.items()
        if times
    }


def detector_command(executable, record, channel, mains_hz, threshold_microvolts=100):
    if mains_hz not in (50, 60):
        raise ValueError("mains_hz must be 50 or 60")
    if not isinstance(channel, int) or channel < 0:
        raise ValueError("channel must be a non-negative integer")
    if not isinstance(threshold_microvolts, int) or threshold_microvolts < 1:
        raise ValueError("threshold_microvolts must be a positive integer")
    return [
        str(Path(executable).resolve()), "-r", Path(record).name, "-s", str(channel),
        "-p", str(mains_hz), "-m", str(threshold_microvolts),
    ]


def run_detector(executable, record, channel, mains_hz, threshold_microvolts=100):
    record = Path(record).resolve()
    with tempfile.TemporaryDirectory(prefix="qtdb_wqrs_") as tmp:
        command = detector_command(
            executable, record, channel, mains_hz, threshold_microvolts
        )
        env = dict(os.environ, WFDB=str(record.parent))
        subprocess.run(
            command, cwd=tmp, env=env, check=True, capture_output=True,
            text=True, timeout=120,
        )
        output = wfdb.rdann(str(Path(tmp) / record.name), "wqrs")
        header = wfdb.rdheader(str(record))
        return annotation_seconds(output, header.fs)


def match_errors(reference, predicted, tolerance_seconds):
    """One-to-one nearest onset matches; return signed prediction-reference ms."""
    candidates = []
    for i, t in enumerate(reference):
        lo = np.searchsorted(predicted, t - tolerance_seconds, side="left")
        hi = np.searchsorted(predicted, t + tolerance_seconds, side="right")
        for j in range(lo, hi):
            candidates.append((abs(float(predicted[j] - t)), i, j))
    used_ref, used_pred, errors = set(), set(), []
    for _, i, j in sorted(candidates):
        if i not in used_ref and j not in used_pred:
            used_ref.add(i)
            used_pred.add(j)
            errors.append(float((predicted[j] - reference[i]) * 1000.0))
    return errors


def summarize_errors(errors, reference_count):
    values = np.asarray(errors, dtype=float)
    return {
        "reference_onsets": int(reference_count),
        "matched_onsets": int(len(values)),
        "match_fraction": float(len(values) / reference_count) if reference_count else None,
        "signed_error_ms_median": float(np.median(values)) if len(values) else None,
        "absolute_error_ms_median": float(np.median(np.abs(values))) if len(values) else None,
        "absolute_error_ms_p90": float(np.percentile(np.abs(values), 90)) if len(values) else None,
    }


def run(data_dir, wqrs_2010, wqrs_paper_text, wqrs_paper_text_v2, threshold_microvolts=100):
    data_dir = Path(data_dir).resolve()
    detectors = {
        "wqrs_2010": Path(wqrs_2010).resolve(),
        "wqrs_paper_text": Path(wqrs_paper_text).resolve(),
        "wqrs_paper_text_v2": Path(wqrs_paper_text_v2).resolve(),
    }
    for name, executable in detectors.items():
        if not executable.is_file():
            raise FileNotFoundError(f"Missing detector executable for {name}: {executable}")

    record_paths = sorted(data_dir.glob("*.hea"))
    if not record_paths:
        raise FileNotFoundError(f"No QTDB record headers found in {data_dir}")

    accum = {
        detector: {
            mains: {
                tolerance: {"reference": 0, "errors": []}
                for tolerance in TOLERANCES_SECONDS
            }
            for mains in (50, 60)
        }
        for detector in detectors
    }
    evaluated, skipped, per_record = [], [], []

    for header_path in record_paths:
        record = header_path.with_suffix("")
        q1c_path = record.with_suffix(".q1c")
        if not q1c_path.is_file():
            skipped.append({"record": record.name, "reason": "q1c_annotation_missing"})
            continue
        try:
            header = wfdb.rdheader(str(record))
            if header.fs is None or header.fs <= 0:
                raise ValueError("invalid_record_sampling_frequency")
            annotation = wfdb.rdann(str(record), "q1c")
            refs_by_channel = manual_qrs_onsets_by_channel(
                annotation, header.fs, header.n_sig
            )
            if not refs_by_channel:
                skipped.append({"record": record.name, "reason": "no_valid_qrs_onset_pairs"})
                continue
            record_result = {
                "record": record.name,
                "sampling_hz": float(header.fs),
                "signal_count": int(header.n_sig),
                "q1c_onsets_by_channel": {
                    str(channel): int(len(refs))
                    for channel, refs in sorted(refs_by_channel.items())
                },
                "detectors": {},
            }
            for detector_name, executable in detectors.items():
                record_result["detectors"][detector_name] = {}
                for channel, references in sorted(refs_by_channel.items()):
                    record_result["detectors"][detector_name][str(channel)] = {}
                    for mains in (50, 60):
                        predicted = run_detector(
                            executable, record, channel, mains, threshold_microvolts
                        )
                        record_result["detectors"][detector_name][str(channel)][str(mains)] = {
                            "predicted_annotations": int(len(predicted)),
                            "tolerances": {},
                        }
                        for tolerance in TOLERANCES_SECONDS:
                            errors = match_errors(references, predicted, tolerance)
                            slot = accum[detector_name][mains][tolerance]
                            slot["reference"] += len(references)
                            slot["errors"].extend(errors)
                            record_result["detectors"][detector_name][str(channel)][str(mains)]["tolerances"][str(tolerance)] = summarize_errors(
                                errors, len(references)
                            )
            evaluated.append(record.name)
            per_record.append(record_result)
        except Exception as exc:
            skipped.append({
                "record": record.name,
                "reason": f"{type(exc).__name__}: {exc}",
            })

    aggregates = {}
    for detector_name in detectors:
        aggregates[detector_name] = {}
        for mains in (50, 60):
            aggregates[detector_name][str(mains)] = {}
            for tolerance in TOLERANCES_SECONDS:
                slot = accum[detector_name][mains][tolerance]
                aggregates[detector_name][str(mains)][str(tolerance)] = summarize_errors(
                    slot["errors"], slot["reference"]
                )

    return {
        "schema_version": 1,
        "protocol_id": "QTDB_Q1C_ALL_AVAILABLE_CHANNEL_AWARE_V2_2026-12-12",
        "scope": "independent_full_qtdb_q1c_qrs_onset_validation",
        "database": "QT Database",
        "database_version": "1.0.0",
        "records_discovered": int(len(record_paths)),
        "records_evaluated": int(len(evaluated)),
        "records_skipped": int(len(skipped)),
        "evaluated_record_ids": evaluated,
        "skipped_records": skipped,
        "annotation": "q1c manual waveform boundaries, annotator 1 second pass",
        "reference_definition": "q1c '(' immediately followed by a beat symbol, same annotation channel, onset-to-beat interval <= 250 ms",
        "channel_policy": "run each detector on the channel explicitly stored in the q1c annotation; no silent channel-0 assumption",
        "signal_policy": "native signal samples and WFDB header calibration; no normalization, resampling, or synthetic gain changes",
        "detectors": {
            "wqrs_2010": {
                "source_commit": DETECTOR_SOURCE_COMMIT,
                "binary_sha256": sha256_file(detectors["wqrs_2010"]),
            },
            "wqrs_paper_text": {
                "base_source_commit": DETECTOR_SOURCE_COMMIT,
                "source_file": "research/wqrs_paper_text.c",
                "source_file_sha256": sha256_file(Path(__file__).with_name("wqrs_paper_text.c")),
                "binary_sha256": sha256_file(detectors["wqrs_paper_text"]),
                "changes": [
                    "10-second initial threshold-learning interval",
                    "local onset level Lmin + (Lmax-Lmin)/100",
                    "local QRS-end level Lmax - (Lmax-Lmin)/20",
                    "fixed -20 ms onset and +20 ms end corrections",
                    "historical v1: local onset/end searches incorrectly anchored at local maximum",
                ],
                "research_only_not_a_complete_paper_reimplementation": True,
            },
            "wqrs_paper_text_v2": {
                "base_source_commit": DETECTOR_SOURCE_COMMIT,
                "source_file": "research/wqrs_paper_text_v2.c",
                "source_file_sha256": sha256_file(Path(__file__).with_name("wqrs_paper_text_v2.c")),
                "binary_sha256": sha256_file(detectors["wqrs_paper_text_v2"]),
                "changes": [
                    "10-second initial threshold-learning interval",
                    "local onset level Lmin + (Lmax-Lmin)/100",
                    "local QRS-end level Lmax - (Lmax-Lmin)/20",
                    "fixed -20 ms onset and +20 ms end corrections",
                    "v2 correction: both local searches restart from threshold-crossing sample tc; onset searches backward and end forward",
                ],
                "research_only_not_a_complete_paper_reimplementation": True,
            },
        },
        "threshold_microvolts": int(threshold_microvolts),
        "mains_frequency_sweep_hz": [50, 60],
        "tolerance_windows_seconds": list(TOLERANCES_SECONDS),
        "matching": "one-to-one nearest onset matching, independently recomputed at each tolerance",
        "metrics": "matched-onset coverage and signed/absolute timing errors among matched events; PPV/specificity are not reported because q1c annotates selected beats only",
        "python_wfdb_version": importlib.metadata.version("wfdb"),
        "per_record": per_record,
        "aggregates": aggregates,
        "limitations": [
            "q1c contains selected manually annotated beats, not dense all-beat references",
            "unmatched detector outputs cannot be called false positives; PPV and specificity are not estimable",
            "QTDB is an external onset-validation dataset, not the Chapman target cohort",
            "the 2010 WQRS source and paper-text candidate are not claimed to be exact reproductions of the 2003 method",
            "no detector is approved for Chapman TDA feature extraction from this experiment alone",
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--wqrs-2010", type=Path, required=True)
    parser.add_argument("--wqrs-paper-text", type=Path, required=True)
    parser.add_argument("--wqrs-paper-text-v2", type=Path, required=True)
    parser.add_argument("--threshold-microvolts", type=int, default=100)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = run(
        args.data_dir, args.wqrs_2010, args.wqrs_paper_text, args.wqrs_paper_text_v2,
        args.threshold_microvolts,
    )
    rendered = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered)
