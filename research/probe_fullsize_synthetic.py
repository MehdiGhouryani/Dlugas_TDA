"""Full-size synthetic interleaved cloud; selected PH-tree vs CBC comparisons.

Research only. Results are not real ECG validation. No input files are read.
"""
import argparse
import importlib.metadata
import json
import platform
import tempfile
import time
from pathlib import Path

import homcloud.interface as hc
import numpy as np


def cloud():
    rng = np.random.default_rng(20261211)
    t = np.arange(1, 5001) / 500
    # Smooth, nonclinical periodic morphology with a small baseline fluctuation.
    waveform = (0.13 * np.sin(2*np.pi*1.1*t)
                + 0.06 * np.sin(2*np.pi*3.4*t)
                + 0.025 * np.sin(2*np.pi*11.3*t)
                + 0.005 * rng.standard_normal(t.size))
    waveform = (waveform - waveform.min()) / np.ptp(waveform)
    y = np.empty(10000)
    y[::2] = np.median(waveform)
    y[1::2] = waveform
    return np.column_stack((np.arange(1, 10001)/1000, y))


def points(value):
    return sorted(set(tuple(map(float, p)) for p in value))


def probe(max_pairs):
    if max_pairs < 1:
        raise ValueError('max_pairs must be positive')
    data = cloud()
    result = {'scope':'full_size_synthetic_selected_pairs_only', 'real_ecg_validation':False,
              'production_backend_changed':False, 'points':len(data),
              'baseline_points':5000, 'seed':20261211, 'max_pairs':max_pairs,
              'python':platform.python_version(), 'versions':{x:importlib.metadata.version(x)
              for x in ('homcloud','numpy','scipy','pulp')}}
    with tempfile.TemporaryDirectory() as tmp:
        start=time.perf_counter()
        with hc.PDList.from_alpha_filtration(data, no_squared=True, save_boundary_map=True,
                     save_phtrees=True, save_to=str(Path(tmp)/'synthetic.pdgm')) as pdlist:
            pd=pdlist.dth_diagram(1)
            result['alpha_and_tree_build_s']=time.perf_counter()-start
            pairs=[pd.pair(i) for i in range(len(pd.births)) if np.isfinite(pd.births[i]) and np.isfinite(pd.deaths[i])]
            result['finite_h1']=len(pairs)
            if not pairs:
                raise RuntimeError('No finite H1 pairs: refusing a vacuous PASS')
            # Most persistent pairs and a deterministic spread across persistence ranks.
            order=sorted(range(len(pairs)),key=lambda i:(-(pairs[i].death_time()-pairs[i].birth_time()),i))
            first=order[:min(30,max_pairs)]
            count=min(max_pairs,len(pairs))
            remaining = count - len(first)
            rest = order[len(first):]
            spread = [rest[i] for i in np.linspace(0, len(rest)-1, remaining, dtype=int)] if remaining else []
            selected=first+spread
            start=time.perf_counter()
            tree=pd.load_phtrees()
            nodes={n.death_index:n for n in tree.all_nodes}
            boundaries=[]
            for i in selected:
                pair=pairs[i]; node=nodes[pair.death_index]
                if node.birth_index!=pair.birth_index:
                    raise ValueError('PH-tree pair identity mismatch')
                boundaries.append(points(node.boundary_points()))
            result['tree_load_and_selected_boundaries_s']=time.perf_counter()-start
            start=time.perf_counter(); mismatch=[]
            for j,i in enumerate(selected):
                pair=pairs[i]
                vol=pair.optimal_volume(solver='PULP_CBC_CMD',solver_options={'msg':False})
                if points(vol.boundary_points())!=boundaries[j]:
                    mismatch.append({'selected_position':j,'persistence_rank':order.index(i)+1})
            result['lp_selected_boundaries_s']=time.perf_counter()-start
            result['checked_pairs']=len(selected)
            result['boundary_mismatches']=mismatch
            result['selected_pair_parity_pass']=len(selected)>0 and not mismatch
            result['selection']='highest persistence first; remaining pairs spread over ranks'
            result['pdgm_size_bytes']=(Path(tmp)/'synthetic.pdgm').stat().st_size
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--max-pairs', type=int, default=50)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args(); result=probe(args.max_pairs)
    value=json.dumps(result,indent=2)+'\n'
    if args.output: args.output.write_text(value)
    print(value)
    raise SystemExit(0 if result['selected_pair_parity_pass'] else 1)
