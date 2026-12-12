"""Compare a pinned external WQRS executable with manually annotated QTDB QRS onsets.

This is a research probe, not a validated feature-extraction detector. QTDB q1c
annotations cover selected beats only, so precision/specificity are not measured.
The input QTDB files remain local. Requires wfdb Python package and compiled WQRS.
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


def hash_file(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b''):
            digest.update(chunk)
    return digest.hexdigest()


def manually_annotated_onsets(annotation, fs):
    # QTDB q1c denotes a QRS onset by '(' immediately before a beat symbol.
    # Accept only explicit adjacent beat labels and a physiologically bounded
    # onset-to-beat interval, so P-wave onset markers are not mislabelled.
    beat_symbols = {'N','L','R','B','A','a','J','S','V','r','F','e','j','n','E','/','f','Q','?'}
    result=[]
    for i in range(len(annotation.sample)-1):
        if annotation.symbol[i]=='(' and annotation.symbol[i+1] in beat_symbols:
            delta=(annotation.sample[i+1]-annotation.sample[i])/fs
            if 0 <= delta <= .25:
                result.append(annotation.sample[i]/fs)
    if not result:
        raise ValueError('No explicit manual onset/beat pairs in annotation')
    return np.asarray(result,dtype=float)


def match(reference, predicted, tolerance=.15):
    # One-to-one nearest matches in order of absolute error, avoiding duplicate
    # use of a detection. No false-positive claim is made outside expert windows.
    candidates=[]
    for i,t in enumerate(reference):
        lo=np.searchsorted(predicted,t-tolerance,'left')
        hi=np.searchsorted(predicted,t+tolerance,'right')
        for j in range(lo,hi):candidates.append((abs(predicted[j]-t),i,j))
    used_r=set();used_p=set();errors=[]
    for _,i,j in sorted(candidates):
        if i not in used_r and j not in used_p:
            used_r.add(i);used_p.add(j);errors.append(float((predicted[j]-reference[i])*1000))
    return errors


def annotation_seconds(annotation, record_fs):
    # WFDB annotations can declare a timebase different from the signal header.
    annotation_fs = annotation.fs if annotation.fs is not None else record_fs
    if not annotation_fs or annotation_fs <= 0:
        raise ValueError('Annotation sampling frequency is unavailable')
    return np.asarray(annotation.sample, dtype=float) / annotation_fs


def detector_command(executable, record, resample=False, mains_hz=60, threshold_microvolts=100):
    if mains_hz not in (50, 60):
        raise ValueError('mains_hz must be 50 or 60')
    if not isinstance(threshold_microvolts, int) or threshold_microvolts < 1:
        raise ValueError('threshold_microvolts must be a positive integer')
    args=[str(Path(executable).resolve()),'-r',Path(record).name,'-s','0',
          '-p',str(mains_hz),'-m',str(threshold_microvolts)]
    if resample:args.append('-R')
    return args


def run_detector(executable, record, resample=False, mains_hz=60, threshold_microvolts=100):
    record=Path(record).resolve()
    args=detector_command(executable,record,resample,mains_hz,threshold_microvolts)
    env=dict(os.environ,WFDB='.')
    subprocess.run(args,cwd=record.parent,env=env,check=True,capture_output=True,text=True,timeout=90)
    output=wfdb.rdann(str(record),'wqrs')
    header=wfdb.rdheader(str(record))
    # WQRS -R writes an annotation time-resolution header. rdann exposes it
    # as output.fs (e.g. 120 Hz); dividing by input fs shifts times severely.
    return annotation_seconds(output, header.fs)


def probe(record_paths, executable, tolerance, threshold_microvolts=100, source_commit='dab2ba403d46648fa314667c9b5400daa0d77ff4'):
    mode_specs=[('raw_250_mains_50hz',False,50),('raw_250_mains_60hz',False,60),
        ('processed_500_mains_50hz',False,50),('processed_500_mains_60hz',False,60),
        ('processed_resample_150hz',True,50),('processed_resample_120hz',True,60)]
    aggregates={label:{'reference':0,'matched':0,'errors_ms':[]} for label,_,_ in mode_specs}
    for record in record_paths:
        record=Path(record).resolve()
        header=wfdb.rdheader(str(record))
        if header.fs != 250:raise ValueError('This probe requires QTDB at its native 250 Hz')
        ann=wfdb.rdann(str(record),'q1c');manual=manually_annotated_onsets(ann,header.fs)
        raw_predictions={mains:run_detector(executable,record,mains_hz=mains,threshold_microvolts=threshold_microvolts)
                         for mains in (50,60)}
        signal=wfdb.rdrecord(str(record),channels=[0]).p_signal[:,0]
        if not np.isfinite(signal).all() or np.ptp(signal)==0:raise ValueError('Invalid input signal')
        signal=(signal-signal.min())/np.ptp(signal)
        interleaved=np.empty(2*len(signal));interleaved[::2]=np.median(signal);interleaved[1::2]=signal
        with tempfile.TemporaryDirectory() as tmp:
            # Treat dimensionless normalized values numerically as mV for this
            # sensitivity experiment only; actual calibration is unresolved.
            wfdb.wrsamp('derived',fs=500,units=['mV'],sig_name=['derived'],
                p_signal=interleaved.reshape(-1,1),fmt=['16'],adc_gain=[1000],baseline=[0],write_dir=tmp)
            converted=Path(tmp)/'derived'
            # Raw original sample j maps to processed sample 2j+1, a 2ms offset.
            processed_predictions={mains:run_detector(executable,converted,mains_hz=mains,threshold_microvolts=threshold_microvolts)-1/500
                                   for mains in (50,60)}
            resampled_predictions={mains:run_detector(executable,converted,resample=True,mains_hz=mains,threshold_microvolts=threshold_microvolts)-1/500
                                   for mains in (50,60)}
        predictions={'raw_250_mains_50hz':raw_predictions[50],'raw_250_mains_60hz':raw_predictions[60],
            'processed_500_mains_50hz':processed_predictions[50],'processed_500_mains_60hz':processed_predictions[60],
            'processed_resample_150hz':resampled_predictions[50],'processed_resample_120hz':resampled_predictions[60]}
        for label,_,_ in mode_specs:
            values=predictions[label]
            errors=match(manual,values,tolerance)
            aggregates[label]['reference']+=len(manual)
            aggregates[label]['matched']+=len(errors)
            aggregates[label]['errors_ms'].extend(errors)
    result={}
    for label,v in aggregates.items():
        err=np.asarray(v['errors_ms'],dtype=float)
        result[label]={'reference_onsets':v['reference'],'matched_within_tolerance':v['matched'],
            'match_fraction':v['matched']/v['reference'],
            'signed_error_ms_median':float(np.median(err)) if len(err) else None,
            'absolute_error_ms_median':float(np.median(np.abs(err))) if len(err) else None,
            'absolute_error_ms_p90':float(np.percentile(np.abs(err),90)) if len(err) else None}
    return {'scope':'three_qtdb_records_selected_expert_qrs_onsets_research_only',
        'records':len(record_paths),'tolerance_seconds':tolerance,'threshold_microvolts':threshold_microvolts,
        'mains_frequency_sweep_hz':[50,60],'qtdb_annotation':'q1c expert 1 second pass',
        'baseline_source':'manually annotated onsets directly preceding beat symbols',
        'source_commit':source_commit,'binary_sha256':hash_file(executable),
        'python_wfdb_version':importlib.metadata.version('wfdb'),
        'processed_calibration_assumption':'dimensionless normalized amplitude treated numerically as mV, gain 1000 ADU/mV; not validated',
        'processed_signal':'whole 15-minute channel min-max normalized and baseline interleaved, not paper 10-second normalization',
        'limitations':['no false positive rate or PPV: annotations are sparse','QTDB is not the target Chapman ECG dataset',
        '250Hz reference input, not 500Hz Chapman','calibration unresolved','no final detector acceptance criterion',
        'comparison uses selected expert onset/beat pairs only','no R-wave detection validated'],
        'modes':result}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--wqrs',type=Path,required=True)
    p.add_argument('--records',nargs='+',type=Path,required=True)
    p.add_argument('--tolerance',type=float,default=.15)
    p.add_argument('--threshold-microvolts',type=int,default=100)
    p.add_argument('--source-commit',default='dab2ba403d46648fa314667c9b5400daa0d77ff4')
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    if not 0 < a.tolerance <= .25:p.error('tolerance must lie in (0, 0.25]')
    text=json.dumps(probe(a.records,a.wqrs,a.tolerance,a.threshold_microvolts,a.source_commit),indent=2)+'\n'
    if a.output:a.output.write_text(text)
    print(text)
