"""Model engine tests using generated data; never a real cohort or clinical result."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import warnings

ROOT=Path(__file__).resolve().parents[1]
DEPS=all(importlib.util.find_spec(x) is not None for x in ('numpy','pandas','scipy','sklearn'))


@unittest.skipUnless(DEPS, 'numeric model dependencies are not installed')
class Models(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scope={}
        n=json.loads((ROOT/'notebooks/DLUGAS_ECG_TDA_REPRODUCTION.ipynb').read_text())
        for c in n['cells']:
            if c['cell_type']=='code':
                src=''.join(c['source']).replace('\nmain(CONFIG)\n','\n')
                exec(compile(src,'<notebook-cell>','exec'),cls.scope)

    def make_data(self):
        np=self.scope['np']; rng=np.random.default_rng(35)
        X=rng.normal(size=(110,38)); y=np.arange(110)%2
        X[:,0]+=1.2*y
        ids=[f'generated-{i:03d}' for i in range(len(y))]
        return ids,X,y

    def test_classification_run_config_requires_literal_acknowledgement_and_integer_budget(self):
        validate = self.scope['validate_classification_run_config']
        with self.assertRaisesRegex(self.scope['InputError'], 'set acknowledgement to True'):
            validate({'classification_diagnostic_acknowledged': 'yes', 'max_new_candidates': 1})
        with self.assertRaisesRegex(self.scope['InputError'], 'nonnegative integer'):
            validate({'classification_diagnostic_acknowledged': True, 'max_new_candidates': True})
        with self.assertRaisesRegex(self.scope['InputError'], 'nonnegative integer'):
            validate({'classification_diagnostic_acknowledged': True, 'max_new_candidates': 1.5})
        self.assertEqual(validate({'classification_diagnostic_acknowledged': True, 'max_new_candidates': 0}), 0)
        self.assertEqual(validate({'classification_diagnostic_acknowledged': True, 'max_new_candidates': 50}), 50)

    def test_threshold_grid_rejects_invalid_positive_class(self):
        with self.assertRaisesRegex(self.scope['InputError'], 'positive_class must be integer 0 or 1'):
            self.scope['threshold_grid_evaluation']({'oof_predictions': []}, True)
        with self.assertRaisesRegex(self.scope['InputError'], 'positive_class must be integer 0 or 1'):
            self.scope['threshold_grid_evaluation']({'oof_predictions': []}, 2)

    def test_runtime_candidate_grid_matches_versioned_json_contract(self):
        from collections import Counter
        contract = json.loads((ROOT/'configs'/'model_grid.json').read_text(encoding='utf-8'))
        specs = self.scope['paper_candidate_grid'](38)
        counts = Counter(spec['model'] for spec in specs)
        expected = {name: item['candidate_count'] for name, item in contract['models'].items()}
        self.assertEqual(dict(counts), expected)
        self.assertEqual(len(specs), 57)
        self.assertEqual(len(specs) * len(contract['N_values']) * len(contract['tasks']), contract['expected_candidates'])
        self.assertEqual(contract['expected_fold_evaluations'], contract['expected_candidates'] * contract['folds'])
        rf = [s['params']['max_features'] for s in specs if s['model'] == 'random_forest']
        self.assertEqual(sorted(rf), sorted([9, 19, 28, 38] * 4))
        gb_depths = {s['params']['max_depth'] for s in specs if s['model'] == 'gradient_boosting'}
        self.assertEqual(gb_depths, {5, 10, 15, 20})

    def test_grid_and_metric_contracts(self):
        grid=self.scope['paper_candidate_grid'](38)
        self.assertEqual(len(grid),57)
        self.assertEqual(len(set(s['model'] for s in grid)),10)
        metric=self.scope['binary_metrics']([0,0,1,1],[0,1,1,1],1)
        self.assertEqual((metric['tp'],metric['fp'],metric['fn'],metric['tn']),(2,1,0,1))
        inverse=self.scope['binary_metrics']([0,0,1,1],[0,1,1,1],0)
        self.assertEqual((inverse['tp'],inverse['fp'],inverse['fn'],inverse['tn']),(1,0,1,2))

    def test_shared_tree_prefixes_match_independent_candidate_fits(self):
        ids, X, y = self.make_data()
        from sklearn.model_selection import StratifiedKFold
        folds = list(StratifiedKFold(5, shuffle=True, random_state=1).split(X, y))
        for model, base in (
            ('random_forest', {'max_features': 19}),
            ('gradient_boosting', {'max_depth': 2}),
        ):
            specs = [
                {'model': model, 'params': {**base, 'n_estimators': n}}
                for n in (5, 10, 15)
            ]
            staged = self.scope['evaluate_tree_prefix_group'](ids, X, y, folds, specs)
            for spec in specs:
                n = spec['params']['n_estimators']
                independent = self.scope['evaluate_candidate'](ids, X, y, folds, spec)
                optimized = staged[n]
                self.assertEqual(optimized['status'], 'success')
                self.assertEqual(optimized['oof_predictions'], independent['oof_predictions'])
                self.assertEqual(optimized['metrics_by_positive_class'], independent['metrics_by_positive_class'])
                self.assertEqual(optimized['auc_class_1'], independent['auc_class_1'])
                if model == 'gradient_boosting':
                    np = self.scope['np']
                    np.testing.assert_allclose(
                        optimized['feature_importance_mean'],
                        independent['feature_importance_mean'],
                        rtol=0, atol=1e-15,
                    )
                    for left, right in zip(optimized['folds'], independent['folds']):
                        np.testing.assert_allclose(
                            left['feature_importance'], right['feature_importance'],
                            rtol=0, atol=1e-15,
                        )

    def test_full_classification_run_uses_shared_prefix_groups_and_resumes(self):
        ids, X, y = self.make_data()
        pd = self.scope['pd']
        columns = self.scope['model_feature_names'](5)
        frame = pd.DataFrame(X, columns=columns)
        frame.insert(0, 'raw_rhythm', ['AFIB' if label else 'SR' for label in y])
        frame.insert(0, 'record_id', ids)
        specs = [
            {'model': 'naive_bayes', 'params': {}},
            {'model': 'random_forest', 'params': {'n_estimators': 5, 'max_features': 19}},
            {'model': 'random_forest', 'params': {'n_estimators': 10, 'max_features': 19}},
            {'model': 'gradient_boosting', 'params': {'n_estimators': 5, 'max_depth': 2}},
            {'model': 'gradient_boosting', 'params': {'n_estimators': 10, 'max_depth': 2}},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            data_path = tmp / 'features.csv'
            frame.to_csv(data_path, index=False)
            config = dict(
                self.scope['CONFIG'],
                classification_data_path=str(data_path),
                classification_n=5,
                classification_task='afib',
                classification_diagnostic_acknowledged=True,
                classification_output_dir=str(tmp / 'results'),
                max_new_candidates=0,
            )
            original = self.scope['evaluate_tree_prefix_group']
            calls = []
            def counted(*args, **kwargs):
                calls.append(len(args[4]))
                return original(*args, **kwargs)
            with patch.dict(self.scope, {
                'paper_candidate_grid': lambda _: specs,
                'evaluate_tree_prefix_group': counted,
            }):
                first = self.scope['run_classification_grid'](config)
                self.assertEqual((first['new_success'], first['cache_hits'], first['failed']), (5, 0, 0))
                self.assertEqual(calls, [2, 2])
                second = self.scope['run_classification_grid'](config)
                self.assertEqual((second['cache_hits'], second['new_success'], second['failed']), (5, 0, 0))
                self.assertEqual(calls, [2, 2])

    def test_ten_models_return_one_oof_row_per_record(self):
        from sklearn.model_selection import StratifiedKFold
        ids,X,y=self.make_data();folds=list(StratifiedKFold(5,shuffle=True,random_state=1).split(X,y))
        models=[('logistic_regression',{}),('lda',{}),('qda',{}),('naive_bayes',{}),
                ('random_forest',{'n_estimators':3,'max_features':10}),
                ('gradient_boosting',{'n_estimators':3,'max_depth':2}),
                ('knn',{'n_neighbors':3}),('svm_linear',{'C':1.}),
                ('svm_radial',{'C':1.,'gamma':.5}),
                ('svm_polynomial',{'C':1.,'gamma':1/38,'degree':2,'coef0':0.})]
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            for name,params in models:
                with self.subTest(model=name):
                    out=self.scope['evaluate_candidate'](ids,X,y,folds,{'model':name,'params':params})
                    self.assertEqual(out['status'],'success')
                    self.assertEqual(len(out['oof_predictions']),len(ids))
                    self.assertEqual(len({r['record_id'] for r in out['oof_predictions']}),len(ids))
                    self.assertEqual(set(out['metrics_by_positive_class']),{'0','1'})
                    if name == 'gradient_boosting': self.assertEqual(len(out['feature_importance_mean']), X.shape[1])
                    self.assertTrue(0<=out['auc_class_1']['pooled_oof']<=1)

    def test_assembly_rejects_incomplete_and_tampered_features(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp); out=tmp/'features';out.mkdir()
            records=[{'record_id':'synthetic-a','raw_rhythm':'AFIB','status':'ok'},
                     {'record_id':'synthetic-b','raw_rhythm':'SR','status':'ok'}]
            audit=tmp/'audit.json';audit.write_text(json.dumps({'records':records,'complete':True}))
            values={name:.1 for name in self.scope['model_feature_names'](5)}
            item={'5':{'status':'ok','features':values}}
            identity={'record_id_hash':hashlib.sha256(b'synthetic-a').hexdigest(),
                      'feature_schema':'5N_plus_13_v1','entropy_mode':'raw_centroid_TA',
                      'feature_algorithm_hash':'synthetic-hash'}
            doc={'identity':identity,'features_by_N':item,
                 'features_sha256':hashlib.sha256(self.scope['_canonical_json'](item)).hexdigest()}
            artifact=out/'one.json';artifact.write_text(json.dumps(doc))
            model=tmp/'model.csv'
            with self.assertRaisesRegex(self.scope['InputError'],'incomplete'):
                self.scope['assemble_model_table'](audit,out,5,model)
            report=self.scope['assemble_model_table'](audit,out,5,model,allow_partial=True)
            self.assertEqual((report['qc_eligible'],report['model_ready']),(2,1))
            self.assertFalse(report['complete_for_N'])
            self.assertEqual(len(self.scope['pd'].read_csv(model)),1)
            doc['features_by_N']['5']['features']['birth_01']=99
            artifact.write_text(json.dumps(doc))
            with self.assertRaisesRegex(ValueError,'checksum'):
                self.scope['assemble_model_table'](audit,out,5,model,allow_partial=True)

    def test_multi_n_feature_assembly_builds_all_matrices_from_one_artifact_scan(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            features_dir = tmp / 'features'
            features_dir.mkdir()
            records = [
                {'record_id': 'synthetic-a', 'raw_rhythm': 'AFIB', 'status': 'ok'},
                {'record_id': 'synthetic-b', 'raw_rhythm': 'SR', 'status': 'ok'},
            ]
            audit = tmp / 'audit.json'
            audit.write_text(json.dumps({'records': records, 'complete': True}))
            for i, record in enumerate(records):
                by_n = {}
                for n in (5, 6):
                    values = {name: float(i + 1) / 10 for name in self.scope['model_feature_names'](n)}
                    by_n[str(n)] = {'status': 'ok', 'features': values}
                identity = {
                    'record_id_hash': hashlib.sha256(record['record_id'].encode()).hexdigest(),
                    'feature_schema': '5N_plus_13_v1',
                    'entropy_mode': 'raw_centroid_TA',
                    'feature_algorithm_hash': 'stable-feature-code',
                }
                artifact = {
                    'identity': identity,
                    'features_by_N': by_n,
                    'features_sha256': hashlib.sha256(self.scope['_canonical_json'](by_n)).hexdigest(),
                }
                (features_dir / f'{i}.json').write_text(json.dumps(artifact))
            outputs = {n: tmp / f'model_N{n}.csv' for n in (5, 6)}
            reports = self.scope['assemble_model_tables'](
                audit, features_dir, [5, 6], outputs, allow_partial=False,
            )
            self.assertEqual(set(reports), {5, 6})
            for n in (5, 6):
                self.assertTrue(reports[n]['complete_for_N'])
                self.assertEqual(reports[n]['model_ready'], 2)
                frame = self.scope['pd'].read_csv(outputs[n])
                self.assertEqual(frame.shape, (2, 5 * n + 15))
                manifest = json.loads(Path(str(outputs[n]) + '.manifest.json').read_text())
                self.assertEqual(manifest['table_sha256'], self.scope['file_sha256'](outputs[n]))

    def test_full_classification_orchestrator_runs_configured_grid_and_both_classes(self):
        calls = []
        reports = []
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            model_dir = tmp / 'models'
            model_dir.mkdir()
            table = model_dir / 'features_N05.csv'
            table.write_text('record_id,raw_rhythm\nsynthetic-a,AFIB\n')
            manifest = {
                'N': 5, 'complete_for_N': True,
                'table_sha256': self.scope['file_sha256'](table),
                'feature_variant': [self.scope['CONFIG']['entropy_mode'], 'stable-feature-code'],
                'feature_artifacts_sha256': 'd' * 64,
                'audit_file_sha256': 'e' * 64,
            }
            Path(str(table) + '.manifest.json').write_text(json.dumps(manifest))
            def fake_grid(config):
                calls.append((config['classification_task'], config['classification_n'],
                              config['max_new_candidates'], config['classification_data_path']))
                return {
                    'status': 'COMPLETED', 'candidate_count': 57,
                    'cache_hits': 0, 'new_success': 57, 'failed': 0, 'pending': 0,
                }
            def fake_summary(output_dir, task, n_values, positive_class, **kwargs):
                reports.append((task, tuple(n_values), positive_class))
                return {'task': task, 'positive_class': positive_class}
            config = dict(
                self.scope['CONFIG'],
                classification_diagnostic_acknowledged=True,
                classification_tasks=['afib'],
                classification_positive_classes=[0, 1],
                cycles_max=5,
                model_tables_dir=str(model_dir),
                classification_output_dir=str(tmp / 'classification'),
                classification_make_plots=False,
            )
            with patch.dict(self.scope, {
                'run_classification_grid': fake_grid,
                'summarize_classification': fake_summary,
            }):
                result = self.scope['run_full_classification'](config)
            self.assertEqual(result['status'], 'COMPLETED')
            self.assertEqual(result['expected_candidates'], 57)
            self.assertEqual(result['completed_candidates'], 57)
            self.assertEqual(calls, [('afib', 5, 0, str(table))])
            self.assertEqual(reports, [('afib', (5,), 0), ('afib', (5,), 1)])
            self.assertTrue((Path(config['classification_output_dir']) / 'full_grid_summary.json').is_file())

    def test_probability_threshold_search_matches_brute_force_for_both_classes(self):
        np=self.scope['np']; rng=np.random.default_rng(2026); rows=[]
        for fold in range(5):
            # Force both classes in every validation fold, with deterministic ties.
            for label in (0,1)*12:
                score=round(float(rng.uniform()),2)
                rows.append({'fold':fold,'y_true':label,'score_class_1':score,
                             'score_kind':'probability_class_1'})
        result={'oof_predictions':rows}
        for positive in (0,1):
            means=[]
            for step in range(1,100):
                threshold=step/100; f1=[]
                for fold in range(5):
                    group=[r for r in rows if r['fold']==fold]
                    truth=[r['y_true'] for r in group]
                    pred=[int(r['score_class_1']>=threshold) for r in group]
                    f1.append(self.scope['binary_metrics'](truth,pred,positive)['f1'])
                means.append(float(np.mean(f1)))
            found=self.scope['threshold_grid_evaluation'](result,positive)
            self.assertAlmostEqual(found['threshold'],(int(np.argmax(means))+1)/100)
            self.assertAlmostEqual(found['metrics']['f1']['mean'],max(means))
        rows[0]['score_kind']='decision_class_1'
        with self.assertRaises(self.scope['InputError']):
            self.scope['threshold_grid_evaluation'](result,1)

    def test_paper_reference_and_rf_N_discrepancy_are_preserved(self):
        tables=self.scope['PAPER_TABLES']
        self.assertEqual(sum(len(v) for v in tables.values()),30)
        self.assertEqual(tables['afib']['random_forest']['N'],4)
        self.assertEqual(tables['afib']['gradient_boosting']['metrics']['f1']['mean'],.967)
        data=self.scope['compare_to_paper']([{'model':'random_forest','N':14,'f1_mean':.95}],
                                             'afib',0,'model_default').iloc[0]
        self.assertTrue(data['paper_N_outside_methods_range'])
        self.assertAlmostEqual(data['f1_difference'], -.005)
        self.assertEqual(data['paper_positive_class'],'unspecified')

    def test_feature_artifacts_to_oof_pipeline(self):
        import hashlib
        from sklearn.model_selection import StratifiedKFold
        np=self.scope['np']; rng=np.random.default_rng(214)
        columns=self.scope['model_feature_names'](5)
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp); directory=tmp/'features'; directory.mkdir()
            records=[]
            for i in range(20):
                identifier=f'test-{i:03d}'
                records.append({'record_id':identifier,'raw_rhythm':'AFIB' if i%2 else 'SR','status':'ok'})
                values=dict(zip(columns,rng.normal(size=len(columns)).tolist()))
                features={'5':{'status':'ok','features':values}}
                identity={'record_id_hash':hashlib.sha256(identifier.encode()).hexdigest(),
                          'feature_schema':'5N_plus_13_v1','entropy_mode':'raw_centroid_TA',
                          'feature_algorithm_hash':'synthetic-hash'}
                doc={'identity':identity,'features_by_N':features,
                     'features_sha256':hashlib.sha256(self.scope['_canonical_json'](features)).hexdigest()}
                (directory/(str(i)+'.json')).write_text(json.dumps(doc))
            audit=tmp/'audit.json';audit.write_text(json.dumps({'complete':True,'records':records}))
            table=tmp/'model.csv'
            summary=self.scope['assemble_model_table'](audit,directory,5,table)
            self.assertTrue(summary['complete_for_N'])
            ids,X,y,cols=self.scope['classification_dataset'](table,5,'afib')
            folds=list(StratifiedKFold(5,shuffle=True,random_state=1).split(X,y))
            result=self.scope['evaluate_candidate'](ids,X,y,folds,{'model':'naive_bayes','params':{}})
            self.assertEqual(len(result['oof_predictions']),20)
            self.assertEqual(set(cols),set(columns))

    def test_model_table_schema_and_candidate_checkpoint(self):
        pd=self.scope['pd'];ids,X,y=self.make_data()
        columns=self.scope['model_feature_names'](5)
        frame=pd.DataFrame(X,columns=columns)
        frame.insert(0,'raw_rhythm',['AFIB' if label else 'SR' for label in y])
        frame.insert(0,'record_id',ids)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'synthetic.csv';frame.to_csv(path,index=False)
            config=dict(self.scope['CONFIG'], classification_data_path=str(path),classification_n=5,
                        classification_task='afib',classification_diagnostic_acknowledged=True,
                        classification_output_dir=str(Path(tmp)/'results'),max_new_candidates=1)
            specs=[{'model':'naive_bayes','params':{}},{'model':'knn','params':{'n_neighbors':3}}]
            with patch.dict(self.scope,{'paper_candidate_grid':lambda _: specs}):
                first=self.scope['run_classification_grid'](config)
                second=self.scope['run_classification_grid'](config)
                self.assertEqual((first['new_success'],first['pending']),(1,1))
                self.assertEqual((second['cache_hits'],second['new_success']),(1,1))
                summary=self.scope['summarize_classification'](config['classification_output_dir'],'afib',[5],positive_class=0,make_plot=False)
                self.assertEqual((summary['successful_expected'],summary['models_selected']),(2,2))
                self.assertTrue((Path(config['classification_output_dir'])/'summary'/'afib_positive_0.csv').exists())
                sweep=self.scope['summarize_classification'](config['classification_output_dir'],'afib',[5],positive_class=0,make_plot=False,threshold_mode='author_style_probability_grid')
                self.assertEqual(sweep['models_selected'],2)
                table=self.scope['pd'].read_csv(Path(config['classification_output_dir'])/'summary'/'afib_positive_0_author_style.csv')
                self.assertTrue(table.loc[table['model']=='naive_bayes','threshold_class_1'].notna().all())
                self.assertTrue(table.loc[table['model']=='knn','threshold_class_1'].isna().all())
                if importlib.util.find_spec('matplotlib') is not None:
                    self.scope['summarize_classification'](config['classification_output_dir'],'afib',[5],positive_class=1,make_plot=True)
                    self.assertTrue((Path(config['classification_output_dir'])/'summary'/'afib_roc_pos_1.png').exists())
            frame['unauthorized_label']=1;frame.to_csv(path,index=False)
            with self.assertRaises(self.scope['InputError']):
                self.scope['classification_dataset'](path,5,'afib')


if __name__=='__main__':unittest.main()
