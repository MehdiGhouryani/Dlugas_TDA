"""Demonstrate method ambiguities using invented cycle metrics only.

No ECG or previous notebook data are used. This is not a production feature extractor.
"""
import json
import math
from pathlib import Path


def author_select(cycles, baseline, n, last_qrs):
    if not 0 <= baseline < 1 or n < 1:
        raise ValueError('invalid baseline or N')
    finite = [c for c in cycles if all(math.isfinite(c[k]) for k in ('p','A','T'))]
    if len(finite) < n:
        return {'status':'insufficient_candidates_before_time_filter', 'selected':[]}
    fraction = .5
    # Author code rescues based on amplitude count, then applies the time cutoff.
    for step in range(10001):
        threshold=baseline+(1-baseline)*fraction
        valid=[c for c in finite if c['A'] < threshold]
        if len(valid) >= n:
            valid=[c for c in valid if c['T'] <= last_qrs]
            valid.sort(key=lambda c:(-c['p'],c['id']))
            return {'status':'ok' if len(valid)>=n else 'insufficient_after_time_filter',
                    'threshold':threshold,'selected':[c['id'] for c in valid[:n]]}
        fraction += .1
    return {'status':'rescue_limit_exceeded','selected':[]}


def strict_select(cycles, baseline, n, last_qrs):
    if not 0 <= baseline < 1 or n < 1:
        raise ValueError('invalid baseline or N')
    limit=(1-baseline)/2
    valid=[c for c in cycles if all(math.isfinite(c[k]) for k in ('p','A','T')) and c['A']<=limit and c['T']<=last_qrs]
    valid.sort(key=lambda c:(-c['p'],c['id']))
    return {'status':'ok' if len(valid)>=n else 'insufficient_cycles','threshold':limit,
            'selected':[c['id'] for c in valid[:n]]}


def experiment():
    # At N=1, low-persistence A is retained at the initial threshold. At N=2,
    # rescue introduces higher-persistence B, changing the top-1 prefix.
    cases=[{'id':'A','p':1.,'A':.3,'T':1.}, {'id':'B','p':2.,'A':.7,'T':1.}]
    n1=author_select(cases,0.,1,2.); n2=author_select(cases,0.,2,2.)
    # An eligible amplitude candidate can be eliminated by the last-QRS cut.
    late=[{'id':'before','p':1.,'A':.2,'T':1.}, {'id':'after','p':2.,'A':.2,'T':3.}]
    status=author_select(late,0.,2,2.)
    bound=[{'id':'equal','p':1.,'A':.5,'T':1.}]
    strict=strict_select(bound,0.,1,2.)
    author=author_select(bound,0.,1,2.)
    impossible=author_select(cases,0.,3,2.)
    return {'scope':'synthetic_counterexamples_only','N1':n1,'N2':n2,
            'same_top1_when_reusing_N2':n1['selected']==n2['selected'][:1],
            'time_cut_after_rescue':status, 'strict_at_boundary':strict,
            'author_at_boundary':author, 'impossible_N':impossible}


if __name__=='__main__':
    value=experiment()
    assert value['same_top1_when_reusing_N2'] is False
    assert value['time_cut_after_rescue']['status']=='insufficient_after_time_filter'
    assert value['strict_at_boundary']['selected']==['equal']
    assert value['author_at_boundary']['threshold']>.5
    assert value['impossible_N']['status']=='insufficient_candidates_before_time_filter'
    result=json.dumps(value,indent=2)+'\n'
    Path('research/FILTER_SYNTHETIC_RESULT.json').write_text(result)
    print(result)
