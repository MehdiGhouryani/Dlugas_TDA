"""QRS onset research: QTDB expert-marked, nonoverlapping 10-second windows.

For each 250 Hz reference segment, resample to 500 Hz, min-max normalize,
interleave the median baseline and run WQRS on the resulting 1000 Hz series.
The normalized signal is assigned several arbitrary mV scales solely for a
sensitivity experiment; no calibration or target-data validation is implied.
"""
import argparse
import json
import tempfile
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
import wfdb
from probe_wqrs_qtdb import hash_file, manually_annotated_onsets, match, run_detector


def segments(reference, duration):
    starts=[]
    for t in reference:
        start=max(0., float(np.floor(t)-2))
        if start+10>duration:continue
        if starts and start < starts[-1]+10:continue
        count=int(np.sum((reference>=start)&(reference<start+10)))
        if count >= 3:starts.append(start)
    return starts


def run(records, executable, tolerance, threshold_microvolts=100, source_commit='de6b1d3981d69060e6a4d1b4e86375fb0d3ed2d1'):
    modes={(gain,mains,flag):{'reference':0,'matched':0,'errors_ms':[]} for gain in (.25,1.,4.) for mains in (50,60) for flag in (False,True)}
    windows=0
    for record in records:
        record=Path(record).resolve(); header=wfdb.rdheader(str(record))
        if header.fs!=250:raise ValueError('Expected QTDB native 250 Hz')
        ann=wfdb.rdann(str(record),'q1c'); manual=manually_annotated_onsets(ann,header.fs)
        signal=wfdb.rdrecord(str(record),channels=[0]).p_signal[:,0]
        for start in segments(manual,len(signal)/header.fs):
            segment=signal[int(start*header.fs):int((start+10)*header.fs)]
            if len(segment)!=2500 or not np.isfinite(segment).all() or np.ptp(segment)==0:
                raise ValueError('Invalid 10-second segment')
            refs=manual[(manual>=start)&(manual<start+10)]-start
            raw500=resample_poly(segment,2,1)
            raw500=(raw500-raw500.min())/np.ptp(raw500)
            processed=np.empty(10000);processed[::2]=np.median(raw500);processed[1::2]=raw500
            windows+=1
            with tempfile.TemporaryDirectory() as tmp:
                path=Path(tmp)/'derived'
                for gain in (.25,1.,4.):
                    # Numeric mV interpretation is an arbitrary sensitivity choice.
                    wfdb.wrsamp('derived',fs=1000,units=['mV'],sig_name=['synthetic_scale'],
                        p_signal=(processed*gain).reshape(-1,1),fmt=['16'],adc_gain=[1000],baseline=[0],write_dir=tmp)
                    for mains in (50,60):
                        for resample in (False,True):
                            # Raw500 sample j aligns to interleaved sample 2j+1.
                            predicted=run_detector(executable,path,resample=resample,mains_hz=mains,
                                threshold_microvolts=threshold_microvolts)-.001
                            errors=match(refs,predicted,tolerance)
                            m=modes[(gain,mains,resample)];m['reference']+=len(refs);m['matched']+=len(errors);m['errors_ms'].extend(errors)
    if not windows:raise ValueError('No eligible windows')
    output=[]
    for (gain,mains,resample),v in modes.items():
        errors=np.asarray(v['errors_ms'],dtype=float)
        output.append({'normalized_numeric_mV_scale':gain,'mains_hz':mains,
          'internal_resample':resample,'internal_resample_target_hz':(120 if mains==60 else 150) if resample else None,
          'annotated_onsets':v['reference'],'matched_onsets':v['matched'],
          'match_fraction':v['matched']/v['reference'],
          'absolute_error_ms_median':float(np.median(abs(errors))) if len(errors) else None,
          'absolute_error_ms_p90':float(np.percentile(abs(errors),90)) if len(errors) else None})
    return {'scope':'QTDB_nonoverlapping_10s_windows_research_only','records':len(records),'windows':windows,
      'tolerance_seconds':tolerance,'threshold_microvolts':threshold_microvolts,
      'mains_frequency_sweep_hz':[50,60],'source_commit':source_commit,
      'binary_sha256':hash_file(executable),'annotation':'QTDB q1c expert 1 second pass',
      'reference_input_fs':250,'upsampled_input_fs':500,'processed_point_rate':1000,
      'limitations':['selected expert onsets only; PPV and false-positive rate not calculated',
        'QTDB is not the Chapman dataset','250-to-500 Hz upsampling is not equivalent to native 500 Hz',
        'normalized amplitude calibration is arbitrary','window selection depends on annotated beats',
        'no acceptance threshold was prespecified','no R-wave validation'], 'modes':output}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--wqrs',type=Path,required=True)
    p.add_argument('--records',nargs='+',type=Path,required=True);p.add_argument('--tolerance',type=float,default=.15)
    p.add_argument('--threshold-microvolts',type=int,default=100)
    p.add_argument('--source-commit',default='de6b1d3981d69060e6a4d1b4e86375fb0d3ed2d1')
    p.add_argument('--output',type=Path);a=p.parse_args()
    if not 0<a.tolerance<=.25:p.error('tolerance must be in (0,0.25]')
    text=json.dumps(run(a.records,a.wqrs,a.tolerance,a.threshold_microvolts,a.source_commit),indent=2)+'\n'
    if a.output:a.output.write_text(text)
    print(text)
