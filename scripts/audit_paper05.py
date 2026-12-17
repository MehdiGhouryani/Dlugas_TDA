"""Verify the frozen Kaggle aggregate, optionally against the original pasted log."""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECEIPT = ROOT / 'research/PAPER_05.json'


def extract(path):
    raw = Path(path).read_bytes()
    log = raw.decode('utf-8-sig')
    if 'DLUGAS_PAPER_05 pipeline' not in log or 'diagnostic=fixed_gbdt' not in log:
        raise ValueError('unexpected pipeline')
    models = {}
    for task, row in re.findall(r'\tMODEL (\w+) (\{.*\})', log):
        if models.setdefault(task, json.loads(row)) != json.loads(row):
            raise ValueError('conflicting model summaries')
    grid = re.findall(r'\tGRID \S+ (\d+) (\d+) failed (\d+)', log)
    done, total, failed = map(int, grid[-1])
    qc = json.loads(re.findall(r'\tQC (\{.*\})', log)[-1])
    return dict(sha256=hashlib.sha256(raw).hexdigest(), models=models,
                final=json.loads(re.findall(r'\t(\{"status":"COHORT_RESEARCH_SCANNED".*\})', log)[-1]),
                grid=dict(success=done, total=total, failed=failed, pending=total-done-failed),
                threshold_probe=qc['threshold_probe'], versions=qc['version_conflicts'],
                penalty_warnings=log.count('Setting penalty=None'))


def verify(data):
    def check(test, name):
        if not test:
            raise ValueError(name)
    end, grid = data['final'], data['grid']
    check(end['grid_status']=='BLOCKED' and end['full_reproduction'] is False
          and end['one_pass_status']=='DIAGNOSTIC_COMPLETE', 'scope')
    check(grid == dict(success=1880, total=4446, failed=0, pending=2566), 'grid')
    c = end['counts']
    check(c['features_extracted'] + c['marker_unresolved'] == end['processed'] == 10646
          and end['remaining']==0, 'cohort')
    check(set(data['models'])==set(data['reference'])==
          {'afib','arrhythmia','morphological_operational'}, 'tasks')
    archive = data['archive']
    check(sum(archive['common'].values())==8815 and sum(archive['source'].values())==10646
          and archive['grid']['status']=='BLOCKED' and archive['partial']=='PARTIAL', 'archive')
    for task, m in data['models'].items():
        ref = data['reference'][task]
        check(m['status']=='DIAGNOSTIC_ONLY' and m['N']==ref['N'], task)
        check(sum(m['source_0_1'])==m['ready']+m['excluded']==10646
              and sum(m['used_0_1'])==m['ready'], 'denominators')
        fixed = archive['fixed'][task]
        check(fixed['auc']['pooled_oof']==m['auc_oof'], 'auc')
        for i, used in enumerate(m['used_0_1']):
            check(abs(used/m['source_0_1'][i]-m['coverage_0_1'][i])<0.000006, 'coverage')
            p = m['positive'][str(i)]
            for key in ('accuracy','f1','ppv','sensitivity','specificity'):
                check(0<=p[key]<=1 and abs(fixed['fold_metrics'][str(i)][key]['mean']-p[key])<1e-6, key)
            for key in ('accuracy','f1'):
                check(abs(p[key]-ref['metrics'][key]['mean']-p['delta_'+key])<0.000002, key)
            check(p['sensitivity']==m['positive'][str(1-i)]['specificity'], 'labels')
        check(0<=m['auc_oof']<=1 and m['positive']['0']['accuracy']==m['positive']['1']['accuracy'], 'scores')


def reconcile(path, data):
    from zipfile import ZipFile
    with ZipFile(path) as z:
        s, r, g = [json.loads(z.read(n)) for n in (
            'dlugas_cohort_summary.json','dlugas_review.json','dlugas_paper_results/grid.json')]
    def require(ok, label):
        if not ok:
            raise ValueError(label)
    require(s['build']=='DLUGAS_PAPER_05' and s['counts']==data['final']['counts']
            and r['tasks']==data['models'] and r['threshold_probe']==data['threshold_probe']
            and s['runtime_pin_differences']==data['versions'], 'log vs archive')
    require(s['grid_status']==s['grid']['status']=='BLOCKED' and g['status']=='PARTIAL'
            and not g['reports'] and not any(x['full_reproduction'] for x in (s,r,g)), 'scope')
    require(sum(x['done'] for x in g['jobs'].values())==g['completed']==1880
            and sum(x['failed'] for x in g['jobs'].values())==g['failed']==0
            and g['completed']+g['pending']==g['expected']==4446, 'job counts')
    require(sum(g['common_by_rhythm'].values())==g['common']==8815
            and g['common']+g['excluded']==g['eligible']==s['eligible']==10646, 'common')
    for task, row in data['models'].items():
        m = s['fixed_screen'][task]
        require(m['paper']==data['reference'][task] and m['auc']['pooled_oof']==row['auc_oof']
                and m['class_counts_0_1']==row['used_0_1'] and m['identity']['N']==row['N']
                and m['status']==row['status'] and not m['full_reproduction'], task)
        counts = s['model_ready_by_N_and_rhythm'][str(row['N'])]
        require(sum(counts.values())==row['ready'], 'ready')
        for label, metrics in row['positive'].items():
            for key, value in metrics.items():
                if not key.startswith('delta_'):
                    require(abs(m['fold_metrics'][label][key]['mean']-value)<0.000001, key)
    return dict(zip_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),
                grid=s['grid'], partial=g['status'], jobs=len(g['jobs']),
                common=g['common_by_rhythm'], source=s['expected_by_rhythm'],
                fixed={t:{k:m[k] for k in ('identity','fold_metrics','auc')} for t,m in s['fixed_screen'].items()},
                method={k:s[k] for k in ('backend','geometry','detector','entropy_mode','method_limits')})


if __name__ == '__main__':
    data = json.loads(RECEIPT.read_text())
    verify(data)
    if len(sys.argv)>1 and extract(sys.argv[1]) != {k:v for k,v in data.items() if k not in ('reference','archive')}:
        raise ValueError('log differs from receipt')
    if len(sys.argv)>2 and reconcile(sys.argv[2],data)!=data['archive']:
        raise ValueError('archive differs from receipt')
    print('PASS | 3 fixed GBDT diagnostics | grid 1880/4446 BLOCKED')
