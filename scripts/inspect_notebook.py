"""Read-only notebook inventory, compilation and heuristic risk report.

Does not execute notebook code, import its dependencies or assert scientific validity.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import re

PATTERNS = {
    'geometry_or_filter_signature_review': r'config_signature|cache_signature|geometry_variant|cycle_filter_policy',
    'record_chunking_review': r'TDA_RECORD_(?:OFFSET|LIMIT)|CHECKPOINT_ZIP_PATH',
    'classification_gates_review': r'COHORT_FEATURE_PASS|ALLOW_PARTIAL_COHORT_CLASSIFICATION|RUN_CLASSIFICATION',
    'detector_review': r'wqrs|QRS|r_peak|R_WAVE',
    'entropy_invalid_value_review': r'nan_to_num|replace\(|entropy|isfinite',
    'lp_or_tree_backend_review': r'optimal_volume|load_phtrees|nodes_of|PULP_CBC_CMD',
    'external_paths_review': r'/home/hunter|/wsu/home|/kaggle/input',
    'runtime_install_review': r'pip install|subprocess|os\.system|exec\(',
}


def inspect(path):
    raw = Path(path).read_bytes()
    notebook = json.loads(raw)
    if notebook.get('nbformat') != 4 or not isinstance(notebook.get('cells'), list):
        raise ValueError('Expected nbformat 4 with cells array')
    report = {'sha256': hashlib.sha256(raw).hexdigest(), 'cells': len(notebook['cells']),
              'code_cells': 0, 'compile_errors': [], 'ipython_transform_required': [],
              'code_cells_with_outputs': [], 'logger_definitions': [],
              'findings': {name: [] for name in PATTERNS},
              'scope': 'static_heuristics_only_no_scientific_validation'}
    for index, cell in enumerate(notebook['cells'], start=1):
        if cell.get('cell_type') != 'code':
            continue
        report['code_cells'] += 1
        source = cell.get('source', '')
        source = ''.join(source) if isinstance(source, list) else source
        if cell.get('outputs'):
            report['code_cells_with_outputs'].append(index)
        # Magics and shell escapes need IPython's parser; do not silently strip
        # them and report compile PASS for unexamined installation/worker code.
        if any(line.lstrip().startswith(('%', '!')) for line in source.splitlines()):
            report['ipython_transform_required'].append(index)
        else:
            try:
                tree = ast.parse(source)
                compile(tree, f'cell_{index}', 'exec')
                report['logger_definitions'].extend(
                    {'cell': index, 'name': n.name} for n in ast.walk(tree)
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and n.name.lower() in {'log', 'logger', 'log_event'})
            except SyntaxError as error:
                report['compile_errors'].append({'cell': index, 'line': error.lineno, 'error': error.msg})
        for name, pattern in PATTERNS.items():
            if re.search(pattern, source, flags=re.I):
                report['findings'][name].append(index)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('notebook', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    report = inspect(args.notebook)
    text = json.dumps(report, indent=2)
    if args.output:
        args.output.write_text(text + '\n')
    print(text)
    raise SystemExit(1 if report['compile_errors'] else 0)
