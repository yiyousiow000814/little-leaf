"""Exercise native shard diagnostics without invoking Godot."""
import json
import subprocess
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from tools.ci import engine_shards


class EngineShardDiagnosticTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.output = Path(directory.name)
        self.path = self.output / 'summary.json'
        self.suites = ['test_fresh_service']
        self.import_row = {'test': 'import', 'checks': 0, 'exit_code': 0, 'failures': []}
        self.suite_row = {'test': self.suites[0], 'checks': 4, 'exit_code': 0, 'failures': []}

    def write_receipt(self, status, rows, **fields):
        self.path.write_text(json.dumps({
            'status': status, 'records': rows,
            'total_checks': sum(row['checks'] for row in rows), **fields,
        }))

    def diagnostic(self, exit_code):
        return engine_shards.shard_diagnostic(self.path, exit_code, self.suites)

    def test_green_requires_complete_successful_receipt_and_exit_zero(self):
        self.write_receipt('passed', [self.import_row, self.suite_row])
        self.assertIn('shard verification passed', self.diagnostic(0))
        self.assertIn('unknown', self.diagnostic(1))
        self.write_receipt('passed', [self.import_row])
        self.assertIn('unknown', self.diagnostic(0))

    def test_assertion_requires_explicit_test_evidence(self):
        failure = dict(self.suite_row, exit_code=1, failures=['Meal was not served'])
        self.write_receipt('failed', [self.import_row, failure])
        self.assertIn('unknown', self.diagnostic(1))
        failure['assertion_failure'] = True
        self.write_receipt('failed', [self.import_row, failure])
        self.assertIn('product-test assertion failed (test_fresh_service)', self.diagnostic(1))

    def test_zero_check_suite_is_neither_an_assertion_nor_a_pass(self):
        empty = dict(self.suite_row, checks=0)
        self.write_receipt('passed', [self.import_row, empty])
        self.assertIn('unknown', self.diagnostic(0))
        self.write_receipt('failed', [self.import_row,
                           dict(empty, exit_code=1, failures=['partial'], assertion_failure=True)])
        self.assertIn('unknown', self.diagnostic(1))

    def test_receipt_must_follow_runner_order_not_shard_assignment_order(self):
        later = dict(self.suite_row, test='test_street_service_save')
        self.suites = [later['test'], *self.suites]
        complete = [self.import_row, self.suite_row, later]
        self.write_receipt('passed', complete)
        self.assertIn('shard verification passed', self.diagnostic(0))
        self.write_receipt('passed', [self.import_row, later, self.suite_row])
        self.assertIn('unknown', self.diagnostic(0))
        assertion = dict(later, exit_code=1, failures=['later assertion'], assertion_failure=True)
        self.write_receipt('failed', [self.import_row, assertion])
        self.assertIn('unknown', self.diagnostic(1))
        self.write_receipt('failed', [self.import_row, self.suite_row, assertion])
        self.assertIn('product-test assertion failed', self.diagnostic(1))
        self.write_receipt('failed', [self.import_row, later], tool_launch_errno='EACCES')
        self.assertIn('unknown', self.diagnostic(1))

    def test_staff_cases_follow_real_runner_order(self):
        self.suites = ['staff-start']
        first = dict(self.suite_row, test='staff-start-empty-profile')
        second = dict(self.suite_row, test='staff-start-fresh')
        self.write_receipt('failed', [self.import_row, first, second], tool_launch_errno='EACCES')
        self.assertIn('infrastructure/tool failure', self.diagnostic(1))
        self.write_receipt('failed', [self.import_row, second, first], tool_launch_errno='EACCES')
        self.assertIn('unknown', self.diagnostic(1))

    def test_tool_error_requires_launch_evidence(self):
        self.write_receipt('failed', [self.import_row], tool_launch_errno='EACCES')
        self.assertIn('infrastructure/tool failure (Godot launch: EACCES)', self.diagnostic(1))
        self.write_receipt('failed', [self.import_row], tool_launch_errno='timeout')
        self.assertIn('unknown', self.diagnostic(1))

    def test_killed_and_timed_out_processes_remain_unknown(self):
        # Linux runner receipts report SIGKILL as -9 or shell status 137, even when read on Windows.
        for exit_code in (-9, 137, None):
            with self.subTest(exit_code=exit_code):
                row = dict(self.suite_row, exit_code=exit_code, timed_out=exit_code is None,
                           assertion_failure=True, failures=['partial assertion'])
                self.write_receipt('failed', [self.import_row, row])
                self.assertIn('unknown', self.diagnostic(1))
        self.assertIn('unknown', self.diagnostic(-9))

    def test_missing_or_malformed_receipt_remains_unknown(self):
        self.assertIn('unknown', self.diagnostic(1))
        for payload in ('{', '[]', '{"status":"failed","records":[null]}'):
            with self.subTest(payload=payload):
                self.path.write_text(payload)
                self.assertIn('unknown', self.diagnostic(1))
        invalid = dict(self.suite_row, failures='assertion', assertion_failure=True)
        self.write_receipt('failed', [self.import_row, invalid])
        self.assertIn('unknown', self.diagnostic(1))

    def test_failed_shard_raises_original_error_and_ignores_prior_receipt(self):
        failed_row = dict(self.suite_row, exit_code=1, failures=['old failure'],
                          assertion_failure=True)
        self.write_receipt('failed', [self.import_row, failed_row])
        error = subprocess.CalledProcessError(1, 'runner')
        argv = ['engine_shards.py', 'run', '--shard', '0', '--count', '1',
                '--output', str(self.output)]
        with (mock.patch.object(engine_shards, 'plan', return_value=[self.suites]),
              mock.patch.object(engine_shards.sys, 'argv', argv),
              mock.patch.object(engine_shards.subprocess, 'run', side_effect=error) as run,
              mock.patch('builtins.print') as diagnostic):
            with self.assertRaises(subprocess.CalledProcessError) as failed:
                engine_shards.main()
        self.assertIs(failed.exception, error)
        self.assertIs(run.call_args.kwargs['check'], True)
        diagnostic.assert_called_once_with(
            'Native engine: incomplete or unknown verification', flush=True)
