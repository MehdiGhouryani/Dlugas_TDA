"""Download and run the full 48-record MIT-BIH WQRS benchmark.

The same verified local MIT-BIH download is reused for both pinned WQRS
revisions. The output is a research artifact, not an exact WFDB bxb result.
"""
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path

import wfdb

from probe_wqrs_mitdb import MITBIH_RECORDS, run

SOURCE_COMMITS = {
    "wqrs_2002": "fe7e0a7e89e27f0820694801a11e1e14048eb315",
    "wqrs_2010": "dab2ba403d46648fa314667c9b5400daa0d77ff4",
}
DATABASE_VERSION = "1.0.0"


def download_records(destination):
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    wfdb.dl_database(
        "mitdb",
        str(destination),
        records=MITBIH_RECORDS,
        annotators=["atr"],
        keep_subdirs=False,
        overwrite=False,
        version=DATABASE_VERSION,
        verbose=True,
    )
    paths = [destination / record for record in MITBIH_RECORDS]
    missing = []
    for record, path in zip(MITBIH_RECORDS, paths):
        for suffix in (".hea", ".atr"):
            if not path.with_suffix(suffix).is_file():
                missing.append(str(path.with_suffix(suffix)))
    if missing:
        raise FileNotFoundError("MIT-BIH download incomplete: " + ", ".join(missing[:12]))
    return paths


def file_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_full(wqrs_2002, wqrs_2010, wqrs_paper_text, wqrs_paper_text_v2, bxb_executable, xform_executable,
             data_dir, threshold_microvolts=100, tolerance_seconds=0.15):
    record_paths = download_records(data_dir)
    compiler = os.environ.get("MITDB_C_COMPILER_VERSION", "not-recorded")
    c_library = os.environ.get("MITDB_WFDB_C_VERSION", "10.7.0")
    detectors = {}
    detector_specs = (
        ("wqrs_2002", Path(wqrs_2002).resolve(), SOURCE_COMMITS["wqrs_2002"]),
        ("wqrs_2010", Path(wqrs_2010).resolve(), SOURCE_COMMITS["wqrs_2010"]),
        ("wqrs_paper_text", Path(wqrs_paper_text).resolve(), SOURCE_COMMITS["wqrs_2010"]),
        ("wqrs_paper_text_v2", Path(wqrs_paper_text_v2).resolve(), SOURCE_COMMITS["wqrs_2010"]),
    )
    for name, executable, source_commit in detector_specs:
        if not executable.is_file():
            raise FileNotFoundError(f"Missing WQRS binary: {executable}")
        result = run(
            record_paths,
            executable,
            threshold_microvolts=threshold_microvolts,
            tolerance_seconds=tolerance_seconds,
            source_commit=source_commit,
            bxb_executable=bxb_executable,
            xform_executable=xform_executable,
        )
        result.update({
            "database": "MIT-BIH Arrhythmia Database",
            "database_version": DATABASE_VERSION,
            "wfdb_c_library_version": c_library,
            "c_compiler": compiler,
        })
        if name in ("wqrs_paper_text", "wqrs_paper_text_v2"):
            variant_filename = "wqrs_paper_text.c" if name == "wqrs_paper_text" else "wqrs_paper_text_v2.c"
            variant_source = Path(__file__).with_name(variant_filename)
            result["source_variant"] = {
                "name": "paper_text_onset_candidate_v1" if name == "wqrs_paper_text" else "paper_text_onset_candidate_v2",
                "base_source_commit": SOURCE_COMMITS["wqrs_2010"],
                "source_file": f"research/{variant_filename}",
                "source_file_sha256": file_sha256(variant_source),
                "changes": [
                    "10-second initial threshold-learning interval",
                    "local onset level Lmin + (Lmax-Lmin)/100",
                    "local QRS-end level Lmax - (Lmax-Lmin)/20",
                    "fixed -20 ms onset and +20 ms end corrections",
                ] + (["v2: local Qb/Sb searches both restart from threshold-crossing sample tc; onset moves backward and end moves forward"] if name == "wqrs_paper_text_v2" else ["v1 retained as historical result; its local search was incorrectly anchored at the local maximum"]),
                "not_a_claim_of_complete_paper_reimplementation": True,
            }
        detectors[name] = result
    return {
        "schema_version": 1,
        "scope": "full_48_record_mitdb_dense_beat_benchmark",
        "record_count_expected": 48,
        "record_count_completed": len(record_paths),
        "record_list": MITBIH_RECORDS,
        "python_wfdb_version": importlib.metadata.version("wfdb"),
        "wfdb_c_library_version": c_library,
        "c_compiler": compiler,
        "threshold_microvolts": threshold_microvolts,
        "matching_tolerance_seconds": tolerance_seconds,
        "detectors": detectors,
        "interpretation": [
            "This benchmark evaluates beat-event detection, not QRS-onset timing.",
            "The custom one-to-one matcher is not a bit-for-bit WFDB bxb implementation.",
            "WQRS NORMAL annotations mark QRS onset; MIT-BIH atr annotations mark reference beat events.",
            "Use the published sensitivity and PPV as a sanity reference, not an exact parity claim.",
            "No detector is approved for Chapman feature extraction from this benchmark alone.",
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wqrs-2002", type=Path, required=True)
    parser.add_argument("--wqrs-2010", type=Path, required=True)
    parser.add_argument("--wqrs-paper-text", type=Path, required=True)
    parser.add_argument("--wqrs-paper-text-v2", type=Path, required=True)
    parser.add_argument("--bxb", type=Path, required=True)
    parser.add_argument("--xform", type=Path, required=True)
    parser.add_argument("--data-dir", type=Path, default=Path("data/mitdb"))
    parser.add_argument("--threshold-microvolts", type=int, default=100)
    parser.add_argument("--tolerance", type=float, default=0.15)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not 0 < args.tolerance <= 0.25:
        parser.error("tolerance must lie in (0, 0.25]")
    report = run_full(
        args.wqrs_2002,
        args.wqrs_2010,
        args.wqrs_paper_text,
        args.wqrs_paper_text_v2,
        args.bxb,
        args.xform,
        args.data_dir,
        args.threshold_microvolts,
        args.tolerance,
    )
    if report["record_count_completed"] != report["record_count_expected"]:
        raise RuntimeError("Full MIT-BIH benchmark did not process all 48 records")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "records": report["record_count_completed"],
        "detectors": {
            name: {"custom_matcher": result["aggregate"], "wfdb_bxb": result["bxb_aggregate"]}
            for name, result in report["detectors"].items()
        },
        "output": str(args.output),
    }, indent=2))
