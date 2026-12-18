"""Export fixed-model metrics and class coverage without rerunning ECG processing."""
import csv
import json
from pathlib import Path
from audit_paper05 import RECEIPT, verify


def export(out):
    data = json.loads(RECEIPT.read_text())
    verify(data)
    out.mkdir(exist_ok=True, parents=True)
    with (out / 'Metrics.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['task','N','positive','source','used','excluded_task','coverage_pct',
                         'accuracy_pct','accuracy_sd_pp','reference_accuracy_pct','delta_pp',
                         'f1_pct','sensitivity_pct','specificity_pct','ppv_pct','auc_oof_pct'])
        for task,m in data['models'].items():
            for i, used in enumerate(m['used_0_1']):
                src = m['source_0_1'][i]
                p = data['archive']['fixed'][task]['fold_metrics'][str(i)]
                acc = p['accuracy']['mean']
                ref = data['reference'][task]['metrics']['accuracy']['mean']
                scores = [used/src,acc,p['accuracy']['sd_sample'],ref,acc-ref,
                          *[p[k]['mean'] for k in ('f1','sensitivity','specificity','ppv')],m['auc_oof']]
                writer.writerow([task,m['N'],i,src,used,m['excluded'],*[round(100*x,4) for x in scores]])
    with (out / 'GridCoverage.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['rhythm','source','grid_common','excluded','coverage_pct'])
        for rhythm,n in data['archive']['source'].items():
            used = data['archive']['common'][rhythm]
            writer.writerow([rhythm,n,used,n-used,round(100*used/n,4)])
    import matplotlib.pyplot as plt
    tasks = ['afib','arrhythmia','morphological_operational']
    models = [data['models'][t] for t in tasks]
    ref = [100*data['reference'][t]['metrics']['accuracy']['mean'] for t in tasks]
    acc = [100*m['positive']['1']['accuracy'] for m in models]
    coverage = [[100*m['used_0_1'][i]/m['source_0_1'][i] for m in models] for i in (0,1)]
    fig,axes = plt.subplots(1,2,figsize=(10,3.2))
    for ax,groups,title,labels in zip(axes,[[ref,acc],coverage],['Accuracy (%)','Class coverage (%)'],
                                      [('Reference','Fixed GBDT'),('Class 0','Class 1')]):
        for i,v in enumerate(groups):
            bars = ax.bar([j+(i-.5)*.37 for j in range(3)],v,.35,
                          color=['#284965','#068780'][i],label=labels[i])
            ax.bar_label(bars,fmt='%.2f',fontsize=8,padding=2)
        ax.set_xticks(range(3),['AFIB','Arrhythmia','Morphology'])
        ax.set_ylim(0,110)
        ax.set_title(title,loc='left',weight='bold')
        ax.legend(ncol=2,loc='upper center',bbox_to_anchor=(.5,-.13),frameon=False)
        ax.spines[['right','top']].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / 'Comparison.png', dpi=200)
    plt.close(fig)


if __name__ == '__main__':
    export(Path('outputs'))
