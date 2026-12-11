"""Synthetic geometry sensitivity diagnostics; no acceptance verdict is inferred.

Computes H1 diagrams for a 10,000-point synthetic cloud at several perturbations.
Compares persistence rank summaries, not matched cycles or bottleneck distance.
"""
import importlib.metadata
import json
import time
from pathlib import Path
import homcloud.interface as hc
import numpy as np
from probe_fullsize_synthetic import cloud


def diagram(points):
    start=time.perf_counter()
    with hc.PDList.from_alpha_filtration(points,no_squared=True) as pdlist:
        pd=pdlist.dth_diagram(1)
        birth=np.asarray(pd.births); death=np.asarray(pd.deaths)
        finite=np.isfinite(birth)&np.isfinite(death)
        persistence=np.sort((death-birth)[finite])[::-1]
        return persistence,time.perf_counter()-start


def run():
    original=cloud(); baseline,elapsed=diagram(original)
    if len(baseline)<30:
        raise RuntimeError('Need at least 30 finite pairs to compare top-30')
    cases=[{'scale':0.,'seed':None,'finite_h1':len(baseline),'alpha_s':elapsed,
            'top30_persistence_max_abs_delta':0.,'top30_persistence_mean_abs_delta':0.}]
    for scale in (1e-9,1e-7,1e-5):
        for seed in (7,11):
            rng=np.random.default_rng(seed)
            delta=rng.normal(0,scale,original.shape)
            perturbed,elapsed=diagram(original+delta)
            if len(perturbed)<30:
                raise RuntimeError('Insufficient pairs for comparison')
            difference=np.abs(perturbed[:30]-baseline[:30])
            cases.append({'scale':scale,'seed':seed,'finite_h1':len(perturbed),'alpha_s':elapsed,
                          'max_abs_coordinate_perturbation':float(np.max(np.abs(delta))),
                          'top30_persistence_max_abs_delta':float(difference.max()),
                          'top30_persistence_mean_abs_delta':float(difference.mean())})
    return {'scope':'synthetic_pd_rank_summary_only', 'real_ecg_validation':False,
            'point_count':len(original), 'baseline_points':5000, 'axis_scales':'seconds and normalized amplitude',
            'versions':{x:importlib.metadata.version(x) for x in ('homcloud','numpy','scipy')},
            'not_computed':['bottleneck_distance','matched_representatives','centroids','model_features'],
            'acceptance_thresholds_set':False, 'cases':cases}


if __name__=='__main__':
    result=json.dumps(run(),indent=2)+'\n'
    Path('research/GEOMETRY_SYNTHETIC_RESULT.json').write_text(result)
    print(result)
