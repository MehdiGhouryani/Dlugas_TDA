"""Compare PH-tree and CBC on local official ECGs and report aggregates only.

ECG traces and identifiers stay local. This does not validate detector markers,
full eligibility, general position, classification or whole-archive integrity.
Run only on official samples whose provenance and local access are documented.
"""
import argparse
import importlib.metadata
import json
import tempfile
import time
from pathlib import Path
import numpy as np
import pandas as pd
import homcloud.interface as hc


def boundary(value):
    return sorted(set(tuple(map(float, point)) for point in value))


def run(files, sample_pairs):
    if not files or sample_pairs < 1:
        raise ValueError('At least one file and one selected pair are required')
    total_pairs=0; tested=0; mismatches=0; negative_y=0; tree_s=0.; lp_s=0.; alpha_s=0.
    baseline_line_counts=[]
    for path in files:
        data=pd.read_csv(path,usecols=['II'])['II'].to_numpy(dtype=float)
        if data.shape!=(5000,) or not np.isfinite(data).all() or np.ptp(data)==0:
            raise ValueError('Input failed Lead-II quality checks')
        data=(data-data.min())/np.ptp(data); baseline=float(np.median(data))
        if baseline>=1:
            raise ValueError('Effective amplitude is undefined when baseline=1')
        amplitudes=np.empty(10000);amplitudes[0::2]=baseline;amplitudes[1::2]=data
        cloud=np.column_stack((np.arange(1,10001)/1000,amplitudes))
        baseline_line_counts.append(int(np.count_nonzero(cloud[0::2,1] == baseline)))
        with tempfile.TemporaryDirectory() as tmp:
            start=time.perf_counter()
            with hc.PDList.from_alpha_filtration(cloud,no_squared=True,save_boundary_map=True,
                    save_phtrees=True,save_to=str(Path(tmp)/'temp.pdgm')) as pdlist:
                pdgm=pdlist.dth_diagram(1)
                alpha_s+=time.perf_counter()-start
                pairs=[pdgm.pair(i) for i in range(len(pdgm.births))
                       if np.isfinite(pdgm.births[i]) and np.isfinite(pdgm.deaths[i])]
                total_pairs+=len(pairs)
                if not pairs: raise ValueError('No finite pairs; cannot claim parity')
                ordered=sorted(pairs,key=lambda p:-(p.death_time()-p.birth_time()))
                selected=ordered[:min(sample_pairs,len(ordered))]
                start=time.perf_counter();tree=pdgm.load_phtrees()
                nodes={node.death_index:node for node in tree.all_nodes}
                tree_bounds=[]
                for pair in selected:
                    node=nodes[pair.death_index]
                    if node.birth_index!=pair.birth_index:raise ValueError('pair identity mismatch')
                    points=boundary(node.boundary_points());tree_bounds.append(points)
                    centroid=np.asarray(points).mean(axis=0)
                    negative_y+=int((centroid[1]-baseline)/(1-baseline)<0)
                tree_s+=time.perf_counter()-start
                start=time.perf_counter()
                for pair,expected in zip(selected,tree_bounds):
                    actual=boundary(pair.optimal_volume(solver='PULP_CBC_CMD',solver_options={'msg':False}).boundary_points())
                    mismatches+=int(actual!=expected);tested+=1
                lp_s+=time.perf_counter()-start
    return {'scope':'selected_real_ecg_pairs_aggregate_only', 'records':len(files),
            'pairs_selected_per_record':sample_pairs,'total_finite_H1':total_pairs,
            'compared_pairs':tested,'boundary_mismatch_pairs':mismatches,
            'negative_effective_y_count_before_filters':negative_y,
            'tree_selected_boundaries_total_s':tree_s,'lp_selected_boundaries_total_s':lp_s,
            'alpha_and_tree_build_total_s':alpha_s,
            'source_integrity':'zip_member_crc_verified_on_download_whole_archive_md5_not_checked',
            'selection':'highest persistence before amplitude and QRS filters',
            'general_position':{
                'status':'known_violation' if any(x >= 3 for x in baseline_line_counts) else 'not_proven',
                'baseline_line_points_per_record':baseline_line_counts,
                'baseline_line_collinear_triples_lower_bound_per_record':[int(x*(x-1)*(x-2)//6) if x >= 3 else 0 for x in baseline_line_counts],
                'scope':'baseline_line_only_not_a_full_general_position_test'
            },
            'caveats':['not exhaustive','no cycle eligibility or QRS validation',
                       'no diagnostic label validation','the baseline-interleaved point cloud violates HomCloud General Position',
                       'zero PH-tree/LP boundary mismatch is conditional on the same potentially degenerate PDGM',
                       'no geometry correctness proof','timings are local research only','not full paper reproduction'],
            'versions':{x:importlib.metadata.version(x) for x in ('homcloud','numpy','scipy','pulp','pandas')}}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('files',nargs='+',type=Path)
    p.add_argument('--sample-pairs',type=int,default=10)
    p.add_argument('--output',type=Path)
    a=p.parse_args();result=run(a.files,a.sample_pairs);text=json.dumps(result,indent=2)+'\n'
    if a.output:a.output.write_text(text)
    print(text)
    raise SystemExit(1 if result['boundary_mismatch_pairs'] else 0)
