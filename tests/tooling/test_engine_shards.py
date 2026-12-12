"""Adversarial coverage and source binding checks; no engine/browser execution."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from tests import run_integration_candidate as runner

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('engine_shards', ROOT / 'tools/ci/engine_shards.py')
shards = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shards)


def check_selectors(consumer, selectors, available):
    seen = set()
    for suite_id in selectors:
        if suite_id not in available:
            raise ValueError(f"{consumer}: undiscoverable suite ID {suite_id!r}")
        if suite_id in seen:
            raise ValueError(f"{consumer}: duplicate suite assignment {suite_id!r}")
        seen.add(suite_id)
    return seen


class EngineSelectorTests(unittest.TestCase):
    def test_ci_selectors_match_runner_discovery(self):
        try:
            available = runner.suite_resources(ROOT)
        except ValueError as error:
            self.fail(f"tests/run_integration_candidate.py: {error}")

        for path in sorted({shards.timing_file(count) for count in shards.SHARD_COUNTS}):
            with self.subTest(timings=path.name):
                # Missing weights are allowed: plan() supplies a fallback.
                check_selectors(path.relative_to(ROOT), shards.read_timings(path), available)

        for count in shards.SHARD_COUNTS:
            with self.subTest(shard_count=count):
                consumer = f"tools/ci/engine_shards.py (count={count})"
                assigned = check_selectors(consumer, sum(shards.plan(count), []), available)
                missing = sorted(available.keys() - assigned)
                self.assertFalse(missing, f"{consumer}: unassigned suite IDs: {', '.join(missing)}")

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.fixture = Path(temp.name)

    def fixture_resources(self, *script_names):
        scripts = self.fixture / 'tests' / 'service'
        scripts.mkdir(parents=True)
        for name in script_names:
            (scripts / f'{name}.gd').touch()
        with mock.patch.object(runner, 'SUITES', [('test_current', 'CURRENT_RESULT')]):
            return runner.suite_resources(self.fixture)

    def test_valid_selectors_and_optional_timing(self):
        available = self.fixture_resources('test_current', 'test_staff_start', 'test_manual_only')
        timings = {'test_current': 3}
        check_selectors('timings.json', timings, available)
        assignments = shards.plan(2, names=list(available), timing=timings)
        self.assertEqual(check_selectors('engine_shards.py', sum(assignments, []), available),
                         {'test_current', 'staff-start'})

    def test_renamed_suite_in_timing_file_fails(self):
        available = self.fixture_resources('test_current')
        path = self.fixture / 'timings.json'
        path.write_text(json.dumps({'seconds': {'test_previous_name': 3}}))
        with self.assertRaisesRegex(ValueError, r"timings\.json: undiscoverable suite ID 'test_previous_name'"):
            check_selectors(path.name, shards.read_timings(path), available)

    def test_registered_suite_without_discoverable_script_fails_when_assigned(self):
        available = self.fixture_resources('test_manual_only')
        with self.assertRaisesRegex(ValueError, r"engine_shards\.py: undiscoverable suite ID 'test_current'"):
            check_selectors('engine_shards.py', ['test_current'], available)

    def test_duplicate_assignment_across_shards_fails(self):
        available = self.fixture_resources('test_current')
        assignments = [['test_current'], ['test_current']]
        with self.assertRaisesRegex(ValueError, r"engine_shards\.py: duplicate suite assignment 'test_current'"):
            check_selectors('engine_shards.py', sum(assignments, []), available)

    def test_duplicate_runner_registration_reports_the_id(self):
        suites = [('test_current', 'CURRENT_RESULT'), ('test_current', 'OTHER_RESULT')]
        with mock.patch.object(runner, 'SUITES', suites):
            with self.assertRaisesRegex(ValueError, r"Duplicate canonical suite ID: test_current"):
                runner.suite_resources(self.fixture)


class EngineShardTests(unittest.TestCase):
    def setUp(self):
        # Restoring the entire Windows environment can drop empty Git config
        # values from child processes. Scope this run identity to the reader.
        environment = mock.patch.object(shards, 'os', wraps=shards.os)
        reader = environment.start()
        self.addCleanup(environment.stop)
        reader.environ = {'GITHUB_RUN_ID': 'local', 'GITHUB_RUN_ATTEMPT': 'local'}
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.names = ['one', 'two', 'three', 'staff-start']
        self.timing = {'one': 80, 'two': 40, 'three': 30, 'staff-start': 10}
        self.assignments = shards.plan(2, self.names, self.timing)
        self.paths = []
        for index, names in enumerate(self.assignments):
            folder = self.root / str(index)
            folder.mkdir()
            path = folder / 'summary.json'
            report = {'status': 'passed', 'source_commit': 'same-source',
                      'player_save_used': False, 'source_sha256': {'source': 'digest'},
                      'workflow_run': 'local', 'workflow_attempt': 'local',
                      'shard': {'index': index, 'count': 2, 'suites': names},
                      'disposable_fixture_retained': False,
                      'records': [{'test': name, 'checks': 1 if name != 'import' else 0,
                                   'exit_code': 0, 'failures': [], 'diagnostics': []}
                                  for name in sorted(shards.expected_records(names) | {'import'})]}
            report['total_checks'] = sum(row['checks'] for row in report['records'])
            path.write_text(json.dumps(report))
            self.paths.append(path)

    def merge(self):
        with mock.patch.object(shards, 'suite_names', return_value=self.names), mock.patch.object(shards, 'plan', return_value=self.assignments):
            return shards.merge_reports(self.paths, 2, 'same-source', self.root / 'merged')

    def mutate(self, apply):
        report = json.loads(self.paths[1].read_text())
        apply(report)
        self.paths[1].write_text(json.dumps(report))

    def test_balanced_complete_plan_and_new_suites(self):
        plan = shards.plan(5)
        flattened = sum(plan, [])
        self.assertEqual(set(flattened), set(shards.suite_names()))
        self.assertEqual(len(flattened), len(set(flattened)))
        self.assertIn('new-suite', sum(shards.plan(2, self.names + ['new-suite'], self.timing), []))
        with self.assertRaises(ValueError): shards.plan(6)

    def test_staff_starts_remain_together_and_complete(self):
        result = self.merge()
        self.assertEqual({r['test'] for r in result['records']}, shards.expected_records(self.names) | {'import'})
        self.assertEqual(len([r for r in result['records'] if r['test'] == 'import']), 1)
        self.assertEqual(result['total_checks'], 8)

    def test_missing_shard_fails(self):
        self.paths.pop()
        with self.assertRaisesRegex(ValueError, 'mandatory'): self.merge()

    def test_wrong_source_and_run_fail(self):
        for key, value in [('source_commit', 'other'), ('workflow_attempt', 'other'), ('player_save_used', True), ('source_sha256', {'source': 'other'})]:
            original = self.paths[1].read_text()
            with self.subTest(key=key):
                self.mutate(lambda r: r.update({key: value}))
                with self.assertRaises(ValueError): self.merge()
            self.paths[1].write_text(original)

    def test_skipped_failed_duplicate_and_missing_suite_fail(self):
        changes = [lambda r: r.update(status='failed'),
                   lambda r: r['records'].pop(),
                   lambda r: r['records'].append(r['records'][0]),
                   lambda r: r['records'][0].update(exit_code=1),
                   lambda r: r['shard'].update(index=0)]
        for change in changes:
            original = self.paths[1].read_text()
            self.mutate(change)
            with self.assertRaises(ValueError): self.merge()
            self.paths[1].write_text(original)

    def test_error_in_deduplicated_import_cannot_disappear(self):
        self.mutate(lambda r: next(row for row in r['records'] if row['test'] == 'import')['diagnostics'].append('ERROR: synthetic import failure'))
        with self.assertRaisesRegex(ValueError, 'diagnostics'): self.merge()


if __name__ == '__main__':
    unittest.main()
