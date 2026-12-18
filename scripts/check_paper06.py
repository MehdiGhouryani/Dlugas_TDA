import os, json, tempfile,sys
from pathlib import Path
src=Path('DLUGAS_UNIFIED.ipynb') if Path('DLUGAS_UNIFIED.ipynb').exists() else Path('notebooks/DLUGAS_UNIFIED.ipynb')
ns={'__name__':'paper06_test'}
for c in json.loads(src.read_text())['cells']:
    if c['cell_type']=='code':
        exec(''.join(c['source']),ns)
globals().update({k:v for k,v in ns.items() if not k.startswith('__')})
from threadpoolctl import threadpool_limits
from collections import Counter
with tempfile.TemporaryDirectory() as tmp,threadpool_limits(limits=1):
 os.chdir(tmp)
 w=Path('cohort_research/test')
 (w/'tables').mkdir(parents=True)
 for n in range(5,31):
    df=pd.DataFrame(np.random.default_rng(n).normal(size=(90,5*n+13)),columns=model_feature_names(n))
    df['record_id']=[str(i) for i in range(90)]
    df['raw_rhythm']=['AFIB','SR','ST']*30
    df.iloc[:,2]=df.iloc[:,1]
    path=w/'tables'/f'features_N{n:02d}.csv'
    df.to_csv(path,index=False)
    atomic_json_write(str(path)+'.manifest.json',dict(N=n,qc_eligible=90,model_ready=90,table_sha256=file_sha256(path)))
 expected=Counter(df.raw_rhythm)
 assert shared_population(w,range(5,31),expected)==expected
 for task,n in zip(['afib','arrhythmia','morphological_operational'],[20,12,10]):
    res=fixed_screen(w,n,task,expected,expected)
    assert np.sum(res['confusion_true_by_pred_0_1'])==90
 print('SCREENS PASS',flush=True)
 cfg=dict(CONFIG,classification_diagnostic_acknowledged=True,check_shared_grid=True,classification_task='afib',classification_output_dir=w/'models',max_new_candidates=0,search_phase='non_tree')
 for n in [5,6]:
    cfg.update(classification_n=n,classification_data_path=w/'common'/f'features_N{n:02d}.csv')
    got=run_classification_grid(cfg)
    print(got,flush=True)
    assert got['new_success']==25
 assert run_classification_grid(cfg)['cache_hits']==25
 for p in (0,1):
    stats=summarize_classification(w/'models','afib',[5,6],p,True)
    assert stats['successful_expected']==50
 print('SUMMARY PASS',flush=True)
 export_checkpoint_bundle('private.zip',{'cohort_research':w.parent})
 import_checkpoint_bundle('private.zip',Path('restore'))
 cfg.update(classification_output_dir='restore/cohort_research/test/models')
 assert run_classification_grid(cfg)['cache_hits']==25
 cfg.update(search_phase='tree_first')
 assert run_classification_grid(cfg)['new_success']==2
 assert summarize_classification(Path(cfg['classification_output_dir']),'afib',[5,6],1,True)['models_selected']==10
 print('TEN FAMILIES PASS')
 f=pd.read_csv(cfg['classification_data_path'],dtype={'record_id':str})
 f.loc[0,'record_id']='alien'
 f.to_csv(cfg['classification_data_path'],index=False)
 try: run_classification_grid(cfg)
 except InputError as e: assert 'ids_sha256' in str(e)
 else: raise AssertionError('foreign cohort accepted')
 print('RESUME AND REJECTION PASS')
