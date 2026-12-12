"""The historical five-shard benchmark is isolated from canonical acceptance."""
import contextlib
import io
import json
import sys
import unittest
from unittest import mock

from tools.ci import engine_shards as shards


class MainFiveTimingBenchmarkTests(unittest.TestCase):
    def test_exact_coverage_and_one_staff_start_group(self):
        report = shards.compare_main5_timing()
        names = shards.suite_names()
        self.assertIs(report['qualification'], False)
        self.assertEqual(report['baseline'], shards.plan(5))
        self.assertNotEqual(report['candidate'], report['baseline'])
        self.assertEqual(set(report['training_runs']), {48212609274, 48218847758, 48220670155})
        self.assertEqual(set(report['holdout_runs']), {48224363524, 48226013261, 48233804058})
        self.assertEqual(len(report['candidate']), 5)
        group_owners = [index for index, group in enumerate(report['candidate']) if 'staff-start' in group]
        self.assertEqual(len(group_owners), 1)
        self.assertCountEqual(sum(report['candidate'], []), names)
        self.assertEqual(shards.expected_records(['staff-start']),
                         {'staff-start-' + case for case in shards.integration_runner().STAFF_START_CASES})

    def test_all_canonical_plans_work_without_benchmark_fixture(self):
        expected = {count: shards.plan(count) for count in shards.SHARD_COUNTS}
        with mock.patch.object(shards, 'MAIN5_TIMING_FIXTURE',
                               shards.ROOT / 'tests/fixtures/DOES-NOT-EXIST.json'):
            self.assertEqual({count: shards.plan(count) for count in shards.SHARD_COUNTS}, expected)

    def test_stale_invalid_or_nonpositive_fixture_fails_closed(self):
        def malformed(change):
            data = json.loads(shards.MAIN5_TIMING_FIXTURE.read_text())
            change(data)
            fake = mock.Mock()
            fake.read_text.return_value = json.dumps(data)
            with mock.patch.object(shards, 'MAIN5_TIMING_FIXTURE', fake):
                with self.assertRaises(ValueError):
                    shards.compare_main5_timing()

        with self.subTest('missing suite'):
            malformed(lambda data: data['seconds'].pop('test_music_panel'))
        with self.subTest('unknown suite'):
            malformed(lambda data: data['seconds'].update({'stale_suite': 5}))
        with self.subTest('nonfinite seconds'):
            malformed(lambda data: data['seconds'].update({'test_music_panel': float('nan')}))
        with self.subTest('boolean seconds'):
            malformed(lambda data: data['seconds'].update({'test_music_panel': True}))
        with self.subTest('zero seconds'):
            malformed(lambda data: data['seconds'].update({'test_music_panel': 0}))
        with self.subTest('overlapping train and holdout'):
            malformed(lambda data: data['holdout_runs'].__setitem__(0, data['training_runs'][0]))

    def test_diagnostic_cli_refuses_other_routes_and_outputs(self):
        postfixes = [['--count', '9'], ['--shard', '0'], ['--reports', 'unused'],
                     ['--output', 'must-not-write']]
        for postfix in postfixes:
            with self.subTest(postfix=postfix):
                with mock.patch.object(sys, 'argv', ['engine_shards.py', 'compare-main5-timing', *postfix]):
                    with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                        shards.main()
                self.assertEqual(error.exception.code, 2)

    def test_diagnostic_cli_emits_no_qualification_and_does_not_launch_suite(self):
        with mock.patch.object(sys, 'argv', ['engine_shards.py', 'compare-main5-timing']):
            with contextlib.redirect_stdout(io.StringIO()) as output:
                with mock.patch.object(shards.subprocess, 'run') as launch:
                    shards.main()
                    launch.assert_not_called()
        report = json.loads(output.getvalue())
        self.assertIs(report['qualification'], False)
        self.assertEqual(report['count'], 5)
