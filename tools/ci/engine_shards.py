"""Balance complete engine coverage; merge only same-source, complete shard reports."""
import argparse
import importlib.util
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
SHARD_COUNTS = (1, 2, 3, 4, 5, 9)
MAIN5_TIMING_FIXTURE = ROOT / 'tests/fixtures/ci10_main5_benchmark_timing.json'


def integration_runner():
    spec = importlib.util.spec_from_file_location('integration_suite', ROOT / 'tests/run_integration_candidate.py')
    suite = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(suite)
    return suite


def suite_names():
    names = [name for name, _ in integration_runner().SUITES]
    if len(names) != len(set(names)):
        raise ValueError('Duplicate canonical suite')
    return names + ['staff-start']


def timing_file(count):
    filename = 'engine_suite_times_pr9.json' if count == 9 else 'engine_suite_times.json'
    return Path(__file__).with_name(filename)


def compare_main5_timing():
    """Return a local A/B selection only; never supply a run or merge assignment."""
    fixture = json.loads(MAIN5_TIMING_FIXTURE.read_text())
    if (not isinstance(fixture, dict) or type(fixture.get('schema')) is not int or fixture['schema'] != 1
            or fixture.get('scope') != 'offline-main-five-shard-benchmark'):
        raise ValueError('Unexpected Main five-shard benchmark timing fixture')
    labels = ('training_runs', 'holdout_runs')
    samples = [fixture.get(label) for label in labels]
    if any(not isinstance(group, list) or len(group) != 3
           or any(type(run) is not int or run <= 0 for run in group) for group in samples):
        raise ValueError('Expected three training and three held-out run IDs')
    if len(set(samples[0] + samples[1])) != 6:
        raise ValueError('Training and held-out run IDs must be distinct')
    names = suite_names()
    timing = fixture.get('seconds')
    if not isinstance(timing, dict) or set(timing) != set(names):
        raise ValueError('Benchmark weights must cover the exact canonical suite IDs')
    if any(type(value) not in (int, float) or not value > 0 or not math.isfinite(value)
           for value in timing.values()):
        raise ValueError('Benchmark suite weights must be finite positive seconds')
    return {
        'purpose': 'local-timing-comparison-only',
        'qualification': False,
        'count': 5,
        'training_runs': samples[0],
        'holdout_runs': samples[1],
        'baseline': plan(5, names=names),
        'candidate': plan(5, names=names, timing=timing),
    }


def read_timings(path):
    return json.loads(path.read_text())['seconds']


def plan(count, names=None, timing=None):
    if count not in SHARD_COUNTS:
        raise ValueError('Use one to five independent engine runners or the nine-runner PR pilot')
    names = suite_names() if names is None else names
    if timing is None:
        timing = read_timings(timing_file(count))
    shards = [[] for _ in range(count)]
    loads = [0.0] * count
    for name in sorted(names, key=lambda name: (-timing.get(name, 5.0), name)):
        index = min(range(count), key=lambda i: (loads[i], i))
        shards[index].append(name)
        loads[index] += timing.get(name, 5.0)
    return shards


def expected_records(names):
    return {name for name in names if name != 'staff-start'} | (
        {'staff-start-' + case for case in integration_runner().STAFF_START_CASES} if 'staff-start' in names else set())


def diagnostic_order(suites):
    runner = integration_runner()
    selected = set(suites)
    order = ['import', *(name for name, _ in runner.SUITES if name in selected)]
    if 'staff-start' in selected:
        order.extend('staff-start-' + case for case in runner.STAFF_START_CASES)
    return order


def shard_diagnostic(path, exit_code, suites):
    """Describe the runner's result without changing its exit or trusting log text."""
    unknown = 'Native engine: incomplete or unknown verification'
    if path is None or exit_code not in (0, 1):
        return unknown
    try:
        report = json.loads(path.read_text())
    except (OSError, ValueError, RecursionError):
        return unknown
    if not isinstance(report, dict) or report.get('status') != ('failed' if exit_code else 'passed'):
        return unknown
    rows = report.get('records')
    expected = diagnostic_order(suites)
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        return unknown
    names = [row.get('test') for row in rows]
    if names != expected[:len(names)]:
        return unknown
    for row in rows:
        if (type(row.get('checks')) is not int
                or row['checks'] < (0 if row['test'] == 'import' else 1)
                or type(row.get('exit_code')) is not int
                or not isinstance(row.get('failures'), list)
                or not all(isinstance(failure, str) and failure.strip() for failure in row['failures'])
                or row.get('timed_out', False) is not False):
            return unknown
    if (type(report.get('total_checks')) is not int
            or report['total_checks'] != sum(row['checks'] for row in rows)):
        return unknown
    prior_rows = rows[:-1] if exit_code and 'tool_launch_errno' not in report else rows
    if any(row['exit_code'] or row['failures'] or row.get('assertion_failure', False) is not False
           for row in prior_rows):
        return unknown
    if not exit_code:
        if names == expected and 'tool_launch_errno' not in report:
            return 'Native engine: shard verification passed'
        return unknown
    if 'tool_launch_errno' in report:
        launch_errno = report['tool_launch_errno']
        if launch_errno in ('ENOENT', 'EACCES', 'ENOEXEC', 'ENOTDIR') and len(names) < len(expected):
            return f'Native engine: infrastructure/tool failure (Godot launch: {launch_errno})'
        return unknown
    if rows:
        last = rows[-1]
        if (last['test'] != 'import' and last['exit_code'] in (0, 1)
                and last.get('assertion_failure') is True and last['failures']):
            return f"Native engine: product-test assertion failed ({last['test']})"
    return unknown


def merge_reports(paths, count, source, output):
    assignments = plan(count)
    if len(paths) != count:
        raise ValueError('All shard reports are mandatory')
    reports = [json.loads(path.read_text()) for path in paths]
    seen, records, source_hashes = set(), [], None
    for report in reports:
        shard = report.get('shard', {})
        index = shard.get('index')
        if not isinstance(index, int) or index not in range(count) or index in seen:
            raise ValueError('Duplicate or unexpected shard')
        seen.add(index)
        if shard.get('count') != count or shard.get('suites') != assignments[index]:
            raise ValueError('Shard assignment differs from canonical coverage')
        if report.get('status') != 'passed' or report.get('source_commit') != source or report.get('player_save_used') is not False:
            raise ValueError('Shard must pass on exact source without player saves')
        if report.get('workflow_run') != os.environ.get('GITHUB_RUN_ID', 'local') or report.get('workflow_attempt') != os.environ.get('GITHUB_RUN_ATTEMPT', 'local'):
            raise ValueError('Shard evidence must come from this run and attempt')
        hashes = report.get('source_sha256')
        if not hashes or (source_hashes is not None and source_hashes != hashes):
            raise ValueError('Shard source bytes differ')
        source_hashes = hashes
        rows = report.get('records', [])
        expected = expected_records(assignments[index]) | {'import'}
        if len(rows) != len(expected) or {r['test'] for r in rows} != expected:
            raise ValueError('Missing or duplicate suite record')
        if report.get('total_checks') != sum(r['checks'] for r in rows):
            raise ValueError('Shard assertion totals differ')
        if any(r['exit_code'] or r['failures'] for r in rows):
            raise ValueError('Failed suite cannot be merged')
        known = {'test_autosave_feedback_adversarial': {
            "ERROR: Parse JSON failed. Error at line 0: Expected 'true', 'false', or 'null', got 'not'"}}
        if any('ERROR:' in line and line not in known.get(r['test'], set())
               for r in rows for line in r['diagnostics']):
            raise ValueError('Engine diagnostics cannot be hidden by shard aggregation')
        for record in rows:
            if record['test'] == 'import' and index != 0:
                continue
            records.append(record)
    if len(records) != len(expected_records(suite_names())) + 1:
        raise ValueError('Complete engine coverage is required')
    # Preserve the complete-gate schema used by build_web.py. That exporter still
    # validates every canonical record and diagnostics before creating any export.
    merged = dict(reports[0])
    merged.pop('shard')
    merged.update(records=sorted(records, key=lambda r: r['test']),
                  total_checks=sum(r['checks'] for r in records),
                  test_processes=len(records) - 1,
                  disposable_fixture_retained=any(r.get('disposable_fixture_retained', True) for r in reports))
    output.mkdir(parents=True, exist_ok=False)
    (output / 'summary.json').write_text(json.dumps(merged, indent=2) + '\n')
    for path in paths:
        for file in path.parent.iterdir():
            if file.name == 'summary.json' or not file.is_file():
                continue
            target = output / file.name
            if target.exists():
                # Imports are independent and retained under their shard identity.
                if file.name == 'import.log':
                    target = output / (path.parent.name + '-import.log')
                else:
                    raise ValueError('Duplicate derived evidence: ' + file.name)
            shutil.copy2(file, target)
    return merged


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['run', 'merge', 'compare-main5-timing'])
    parser.add_argument('--count', type=int, default=5)
    parser.add_argument('--shard', type=int)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--reports', type=Path)
    args = parser.parse_args()
    if args.action == 'compare-main5-timing':
        if args.count != 5 or any(value is not None for value in (args.shard, args.reports, args.output)):
            parser.error('This read-only comparison requires count=5 and no shard, reports or output argument')
        try:
            comparison = compare_main5_timing()
        except (OSError, ValueError, OverflowError) as error:
            parser.error(str(error))
        print(json.dumps(comparison, indent=2))
        return
    if args.output is None:
        parser.error('the following arguments are required: --output')
    if args.action == 'run':
        assignments = plan(args.count)
        if args.shard not in range(args.count):
            parser.error('Valid shard index required')
        suites = assignments[args.shard]
        path = args.output / 'summary.json'
        diagnostic_path = None if path.exists() else path
        try:
            subprocess.run([sys.executable, str(ROOT / 'tests/run_integration_candidate.py'),
                            '--unpaced-ui', '--only', *suites, '--output', str(args.output),
                            '--lock', str(args.output.with_suffix('.lock'))], check=True)
        except subprocess.CalledProcessError as error:
            print(shard_diagnostic(diagnostic_path, error.returncode, suites), flush=True)
            raise
        except OSError as error:
            if isinstance(error, (FileNotFoundError, PermissionError)):
                print('Native engine: infrastructure/tool failure (could not launch Python runner)', flush=True)
            else:
                print('Native engine: incomplete or unknown verification', flush=True)
            raise
        print(shard_diagnostic(path, 0, suites), flush=True)
        report = json.loads(path.read_text())
        report.update(shard={'index': args.shard, 'count': args.count, 'suites': assignments[args.shard]},
                      workflow_run=os.environ.get('GITHUB_RUN_ID', 'local'),
                      workflow_attempt=os.environ.get('GITHUB_RUN_ATTEMPT', 'local'))
        path.write_text(json.dumps(report, indent=2) + '\n')
    else:
        source = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip()
        merge_reports(sorted(args.reports.glob('*/summary.json')), args.count, source, args.output)


if __name__ == '__main__':
    main()
