"""Dense beat-detection benchmark for pinned WQRS on MIT-BIH Arrhythmia Database.

This evaluates beat detection (sensitivity/PPV), not QRS-onset timing. The
MIT-BIH reference annotations are dense beat labels; onset timing is evaluated
separately with QTDB q1c. Results are a project benchmark, not an exact bxb
reimplementation. Requires WFDB Python, SciPy, NumPy, and a compiled WQRS binary.
"""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

import numpy as np
from scipy.signal import resample_poly
import wfdb

from probe_wqrs_qtdb import run_detector

SOURCE_COMMIT_2002 = "fe7e0a7e89e27f0820694801a11e1e14048eb315"
MITBIH_RECORDS = ["100","101","102","103","104","105","106","107","108","109","111","112","113","114","115","116","117","118","119","121","122","123","124","200","201","202","203","205","207","208","209","210","212","213","214","215","217","219","220","221","222","223","228","230","231","232","233","234"]
BEAT_SYMBOLS = {
    "N", "L", "R", "B", "A", "a", "J", "S", "V", "r", "F", "e",
    "j", "n", "E", "/", "f", "Q", "?"
}
MODE_SPECS = (
    ("native_250hz_mains_50hz", False, 50),
    ("native_250hz_mains_60hz", False, 60),
    ("resampled_150hz_mains_50hz", True, 50),
    ("resampled_120hz_mains_60hz", True, 60),
)


def hash_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def record_base(value):
    path = Path(value).resolve()
    if path.suffix.lower() in (".hea", ".dat"):
        path = path.with_suffix("")
    return path


def reference_beat_times(annotation, signal_fs):
    """Return only reference beat annotations, converted with their own timebase."""
    annotation_fs = annotation.fs if annotation.fs is not None else signal_fs
    if not annotation_fs or annotation_fs <= 0:
        raise ValueError("Reference annotation sampling frequency is unavailable")
    samples = [
        sample for sample, symbol in zip(annotation.sample, annotation.symbol)
        if symbol in BEAT_SYMBOLS
    ]
    if not samples:
        raise ValueError("No beat annotations found in the selected reference annotation")
    return np.asarray(samples, dtype=float) / float(annotation_fs)


def match_counts(reference, predicted, tolerance_seconds=0.15):
    """Greedy one-to-one nearest matching; returns TP/FP/FN and derived metrics."""
    reference = np.asarray(reference, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    if (reference.ndim != 1 or predicted.ndim != 1
            or not np.isfinite(reference).all() or not np.isfinite(predicted).all()):
        raise ValueError("Reference and predicted beat times must be finite 1-D arrays")
    if tolerance_seconds <= 0:
        raise ValueError("tolerance_seconds must be positive")
    reference = np.sort(reference)
    predicted = np.sort(predicted)
    candidates = []
    for i, time_value in enumerate(reference):
        lo = np.searchsorted(predicted, time_value - tolerance_seconds, side="left")
        hi = np.searchsorted(predicted, time_value + tolerance_seconds, side="right")
        for j in range(lo, hi):
            candidates.append((abs(predicted[j] - time_value), i, j))
    used_reference, used_predicted = set(), set()
    for _, i, j in sorted(candidates):
        if i not in used_reference and j not in used_predicted:
            used_reference.add(i)
            used_predicted.add(j)
    tp = len(used_reference)
    fp = len(predicted) - tp
    fn = len(reference) - tp
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "reference_beats": len(reference),
        "detected_beats": len(predicted),
        "sensitivity": tp / (tp + fn) if tp + fn else None,
        "positive_predictive_value": tp / (tp + fp) if tp + fp else None,
    }


def xform_command(executable, record_path, output_dir, answer_file):
    """Build the official WFDB xform command for single-channel 250-Hz conversion."""
    return [
        str(Path(executable).resolve()), "-i", record_base(record_path).name,
        "-n", "mitdb_250hz", "-s", "0", "-a", "atr",
        "-S", str(Path(answer_file).resolve()),
    ]


def make_250hz_record_wfdb_xform(record_path, output_dir, executable):
    """Use WFDB C xform's documented linear interpolation and copy atr annotations."""
    record_path = record_base(record_path)
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    answers = output_dir / "xform.answers"
    # Prompts: output Hz, output directory, format, gain, ADC resolution, ADC zero.
    answers.write_text("250\n\n\n\n\n\n", encoding="utf-8")
    command = xform_command(executable, record_path, output_dir, answers)
    subprocess.run(
        command, cwd=output_dir, env=dict(os.environ, WFDB=str(record_path.parent)),
        check=True, capture_output=True, text=True, timeout=120,
    )
    output_record = output_dir / "mitdb_250hz"
    converted_header = wfdb.rdheader(str(output_record))
    if not np.isclose(float(converted_header.fs), 250.0):
        raise RuntimeError(f"WFDB xform produced unexpected sampling rate: {converted_header.fs}")
    if not output_record.with_suffix(".atr").is_file():
        raise RuntimeError("WFDB xform did not copy the reference atr annotations")
    return output_record


def make_250hz_record(record_path, output_dir, reference_annotation=None, xform_executable=None):
    if xform_executable is not None:
        return make_250hz_record_wfdb_xform(record_path, output_dir, xform_executable)
    """Resample MIT-BIH signal 0 from 360 Hz to 250 Hz, preserving physical units."""
    record_path = record_base(record_path)
    record = wfdb.rdrecord(str(record_path), channels=[0], physical=True)
    if not np.isclose(float(record.fs), 360.0):
        raise ValueError(f"Expected MIT-BIH 360 Hz input, got {record.fs}")
    if record.p_signal is None:
        raise ValueError("Physical signal samples are unavailable")
    signal = np.asarray(record.p_signal[:, 0], dtype=float)
    if signal.ndim != 1 or not np.isfinite(signal).all() or np.ptp(signal) <= 0:
        raise ValueError("MIT-BIH signal 0 is invalid")
    gain = record.adc_gain[0]
    if gain is None or not np.isfinite(float(gain)) or float(gain) <= 0:
        raise ValueError("Original WFDB ADC gain is required for calibrated resampling")
    baseline_values = getattr(record, 'baseline', None)
    baseline = (baseline_values[0] if baseline_values is not None and len(baseline_values) > 0
                and baseline_values[0] is not None else 0)
    unit = record.units[0]
    if not unit:
        raise ValueError("Original physical signal unit is required")
    resampled = resample_poly(signal, up=25, down=36)
    output_dir = Path(output_dir)
    wfdb.wrsamp(
        "mitdb_250hz",
        fs=250,
        units=[unit],
        sig_name=[record.sig_name[0]],
        p_signal=resampled.reshape(-1, 1),
        fmt=["16"],
        adc_gain=[float(gain)],
        baseline=[int(baseline)],
        write_dir=str(output_dir),
    )
    if reference_annotation is not None:
        annotation_fs = (reference_annotation.fs if reference_annotation.fs is not None
                         else record.fs)
        if not annotation_fs or annotation_fs <= 0:
            raise ValueError("Reference annotation sampling frequency is unavailable")
        mapped_samples = np.rint(
            np.asarray(reference_annotation.sample, dtype=float) * 250.0 / float(annotation_fs)
        ).astype(np.int64)
        wfdb.wrann(
            "mitdb_250hz", "atr", sample=mapped_samples,
            symbol=reference_annotation.symbol,
            subtype=reference_annotation.subtype,
            chan=reference_annotation.chan,
            num=reference_annotation.num,
            aux_note=reference_annotation.aux_note,
            fs=250, write_dir=str(output_dir),
        )
    return output_dir / "mitdb_250hz"


def parse_bxb_output(output):
    """Parse official WFDB bxb QRS sensitivity/PPV percentages and counts."""
    sensitivity = re.search(
        r"QRS sensitivity:\s*([0-9.]+)%\s*\((\d+)/(\d+)\)", output
    )
    ppv = re.search(
        r"QRS positive predictivity:\s*([0-9.]+)%\s*\((\d+)/(\d+)\)", output
    )
    if sensitivity is None or ppv is None:
        raise ValueError("Could not parse QRS sensitivity and PPV from WFDB bxb output")
    return {
        "sensitivity_percent_reported": float(sensitivity.group(1)),
        "sensitivity_numerator": int(sensitivity.group(2)),
        "reference_beat_denominator": int(sensitivity.group(3)),
        "positive_predictivity_percent_reported": float(ppv.group(1)),
        "ppv_numerator": int(ppv.group(2)),
        "detected_beat_denominator": int(ppv.group(3)),
    }


def run_bxb(executable, record_path, include_from_start=False):
    record_path = Path(record_path).resolve()
    command = [str(Path(executable).resolve()), "-r", record_path.name, "-a", "atr", "wqrs"]
    if include_from_start:
        command.extend(["-f", "0"])
    completed = subprocess.run(
        command, cwd=record_path.parent, env=dict(os.environ, WFDB="."),
        check=True, capture_output=True, text=True, timeout=60,
    )
    return parse_bxb_output(completed.stdout + "\n" + completed.stderr)


def aggregate_bxb(per_record):
    """Pool bxb numerators/denominators; never average per-record percentages."""
    output = {}
    for label, _, _ in MODE_SPECS:
        output[label] = {}
        for window in ("default_5min_learning_exclusion", "full_record_from_zero"):
            tp_sensitivity = reference_total = tp_ppv = detected_total = 0
            for record in per_record:
                values = record["bxb_modes"][label][window]
                tp_sensitivity += values["sensitivity_numerator"]
                reference_total += values["reference_beat_denominator"]
                tp_ppv += values["ppv_numerator"]
                detected_total += values["detected_beat_denominator"]
            output[label][window] = {
                "tp": tp_sensitivity,
                "reference_beats": reference_total,
                "detected_beats": detected_total,
                "sensitivity_percent": 100.0 * tp_sensitivity / reference_total if reference_total else None,
                "positive_predictivity_percent": 100.0 * tp_ppv / detected_total if detected_total else None,
            }
    return output


def evaluate_record(record_path, executable, threshold_microvolts=100,
                    tolerance_seconds=0.15, bxb_executable=None, xform_executable=None):
    record_path = record_base(record_path)
    header = wfdb.rdheader(str(record_path))
    if not np.isclose(float(header.fs), 360.0):
        raise ValueError(f"Expected MIT-BIH 360 Hz record, got {header.fs}")
    annotation = wfdb.rdann(str(record_path), "atr")
    reference = reference_beat_times(annotation, header.fs)
    mode_results = {}
    bxb_results = {}
    with tempfile.TemporaryDirectory() as tmp:
        detector_record = make_250hz_record(record_path, tmp, annotation, xform_executable)
        for label, resample, mains_hz in MODE_SPECS:
            predicted = run_detector(
                executable,
                detector_record,
                resample=resample,
                mains_hz=mains_hz,
                threshold_microvolts=threshold_microvolts,
            )
            mode_results[label] = match_counts(reference, predicted, tolerance_seconds)
            if bxb_executable is not None:
                bxb_results[label] = {
                    "default_5min_learning_exclusion": run_bxb(bxb_executable, detector_record, False),
                    "full_record_from_zero": run_bxb(bxb_executable, detector_record, True),
                }
    result = {"record": record_path.name, "reference_beats": len(reference), "modes": mode_results}
    if bxb_executable is not None:
        result["bxb_modes"] = bxb_results
    return result


def aggregate_results(per_record):
    aggregate = {}
    for label, _, _ in MODE_SPECS:
        totals = {"tp": 0, "fp": 0, "fn": 0, "reference_beats": 0, "detected_beats": 0}
        for record in per_record:
            row = record["modes"][label]
            for key in totals:
                totals[key] += row[key]
        tp, fp, fn = totals["tp"], totals["fp"], totals["fn"]
        aggregate[label] = {
            **totals,
            "sensitivity": tp / (tp + fn) if tp + fn else None,
            "positive_predictive_value": tp / (tp + fp) if tp + fp else None,
        }
    return aggregate


def run(records, executable, threshold_microvolts=100, tolerance_seconds=0.15,
        source_commit=SOURCE_COMMIT_2002, bxb_executable=None, xform_executable=None):
    if not records:
        raise ValueError("At least one MIT-BIH record is required")
    if threshold_microvolts < 1 or tolerance_seconds <= 0:
        raise ValueError("Threshold and matching tolerance must be positive")
    per_record = [
        evaluate_record(record, executable, threshold_microvolts, tolerance_seconds, bxb_executable, xform_executable)
        for record in records
    ]
    return {
        "scope": "MIT_BIH_dense_beat_annotation_benchmark_not_qrs_onset_validation",
        "records": len(per_record),
        "record_list": [record_base(record).name for record in records],
        "reference_annotation": "MIT-BIH atr",
        "source_commit": source_commit,
        "binary_sha256": hash_file(executable),
        "python_wfdb_version": importlib.metadata.version("wfdb"),
        "threshold_microvolts": threshold_microvolts,
        "tolerance_seconds": tolerance_seconds,
        "input_sampling_hz": 360,
        "benchmark_sampling_hz": 250,
        "signal_resampling_method": "WFDB C xform linear interpolation" if xform_executable is not None else "SciPy resample_poly up=25 down=36",
        "xform_executable_sha256": hash_file(xform_executable) if xform_executable is not None else None,
        "mains_frequency_sweep_hz": [50, 60],
        "resampling_modes": ["native_250hz", "WFDB_R_120_or_150_Hz"],
        "per_record": per_record,
        "aggregate": aggregate_results(per_record),
        "bxb_executable_sha256": hash_file(bxb_executable) if bxb_executable is not None else None,
        "bxb_aggregate": aggregate_bxb(per_record) if bxb_executable is not None else None,
        "bxb_comparison_windows": {
            "default_5min_learning_exclusion": "WFDB bxb default start time (5:00), standard 150 ms match window",
            "full_record_from_zero": "WFDB bxb -f 0, standard 150 ms match window",
        } if bxb_executable is not None else None,
        "limitations": [
            "MIT-BIH evaluates beat-event detection, not QRS-onset timing",
            "360-to-250 Hz resampling is a project-controlled approximation; it is not proof of exact reproduction of the original authors' resampling",
            "the matching routine is one-to-one nearest matching within the configured tolerance, not the WFDB bxb executable",
            "mains-frequency sweep is sensitivity analysis; it does not identify the true mains frequency for each source record",
            "this benchmark does not validate R-wave peak location or Chapman target-domain performance",
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wqrs", type=Path, required=True)
    parser.add_argument("--records", nargs="+", type=Path, required=True)
    parser.add_argument("--threshold-microvolts", type=int, default=100)
    parser.add_argument("--tolerance", type=float, default=0.15)
    parser.add_argument("--source-commit", default=SOURCE_COMMIT_2002)
    parser.add_argument("--bxb", type=Path)
    parser.add_argument("--xform", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = json.dumps(
        run(args.records, args.wqrs, args.threshold_microvolts, args.tolerance, args.source_commit, args.bxb, args.xform),
        indent=2,
    ) + "\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    print(result)
