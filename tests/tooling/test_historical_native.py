"""Verify only complete pinned old native reports can skip the native process."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import yaml

from tools.ci import historical_native as native


ROOT = Path(__file__).resolve().parents[2]


class HistoricalNative(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        self.cache = self.temp / 'old-engine-reuse'
        self.evidence = self.temp / 'old-engine-evidence'
        self.output = self.temp / 'output'
        self.files = {
            'summary.json': b'{"seconds": 2.7, "status": "passed", "total_checks": 20}',
            'test_intro_lifecycle_headless.log': b'/integration-saveguard-1234abcd/test',
            'test.log': b'passed',
        }
        pins = patch.object(native, 'SOURCES', {native.digest(self.files): '123'})
        pins.start()
        self.addCleanup(pins.stop)

    def invoke(self, command, **env):
        self.output.write_text('')
        with patch.dict(os.environ, RUNNER_TEMP=str(self.temp), GITHUB_OUTPUT=str(self.output),
                        GITHUB_RUN_ID='42', GITHUB_RUN_ATTEMPT='3', **env), patch.object(
                            sys, 'argv', ['historical_native.py', command]):
            native.main()
        return self.output.read_text().strip()

    def test_reuse_includes_all_diagnostics_and_separate_provenance(self):
        native.copy_evidence(self.files, self.evidence)
        dest = self.temp / 'old-web-build/evidence'
        dest.mkdir(parents=True)
        self.assertEqual(self.invoke('record', REUSED='false'), 'seed=true')
        self.evidence.rename(self.temp / 'prior')
        self.assertEqual(self.invoke('restore', EXACT_HIT='true'), 'reused=true')
        self.assertEqual(native.verified(self.evidence), self.files)
        self.invoke('record', REUSED='true')
        receipt = json.loads((dest / 'historical-native.json').read_bytes())
        self.assertTrue(receipt['native_reused'])
        self.assertEqual(receipt['reference_main_run'], '123')
        self.assertEqual(receipt['export_run'], '42')
        (self.evidence / 'test.log').write_text('edited after validation')
        with self.assertRaises(ValueError):
            self.invoke('record', REUSED='true')

    def test_only_elapsed_time_and_profile_nonce_can_vary(self):
        files = self.files.copy()
        files['summary.json'] = files['summary.json'].replace(b'2.7', b'11.23')
        files['test_intro_lifecycle_headless.log'] = b'/integration-saveguard-abcd_879/test'
        self.assertEqual(native.digest(files), native.digest(self.files))
        native.copy_evidence(files, self.cache)
        for change in (b'failed', b'passed but different', b'ERROR:', b''):
            (self.cache / 'test.log').write_bytes(change)
            self.assertIsNone(native.verified(self.cache))
        (self.cache / 'test.log').write_bytes(b'passed')
        (self.cache / 'summary.json').write_bytes(files['summary.json'].replace(b'20', b'19'))
        self.assertIsNone(native.verified(self.cache))

    def test_missing_stale_extra_and_corrupt_cache_require_rebuild(self):
        self.assertEqual(self.invoke('restore', EXACT_HIT='true'), 'reused=false')
        native.copy_evidence(self.files, self.cache)
        self.assertEqual(self.invoke('restore', EXACT_HIT='false'), 'reused=false')
        (self.cache / 'unknown').mkdir()
        self.assertEqual(self.invoke('restore', EXACT_HIT='true'), 'reused=false')
        (self.cache / 'unknown').rmdir()
        (self.cache / 'summary.json').write_bytes(b'corrupt')
        self.assertEqual(self.invoke('restore', EXACT_HIT='true'), 'reused=false')
        (self.cache / 'summary.json').unlink()
        self.assertEqual(self.invoke('restore', EXACT_HIT='true'), 'reused=false')
        self.assertFalse(self.evidence.exists())

    def test_only_ordinary_runs_can_request_reuse_and_no_export_is_cached(self):
        jobs = yaml.safe_load((ROOT / '.github/workflows/build-web.yml').read_text())['jobs']
        steps = jobs['historical']['steps']
        ids = {step['id']: step for step in steps if 'id' in step}
        self.assertIn('needs.guard.outputs.parallel_ci', ids['old']['env']['ORDINARY'])
        self.assertIn('"$ORDINARY" == true', ids['old']['run'])
        self.assertIn('^(pull_request|push)$', ids['old']['run'])
        self.assertIn('"$GITHUB_REF_TYPE" != tag', ids['old']['run'])
        self.assertIn('= ' + native.COMMIT, ids['old']['run'])
        self.assertIn("github.ref == 'refs/heads/main'", ids['native_save']['if'])
        self.assertIn("github.event_name == 'push'", ids['native_save']['if'])
        for step in ('native_cache', 'native_save'):
            self.assertEqual(ids[step]['with'], {'key': '${{ steps.old.outputs.key }}',
                             'path': '${{ runner.temp }}/old-engine-reuse'})
        self.assertIn("steps.native_cache.outcome == 'success'", ids['native_check']['env']['EXACT_HIT'])
        self.assertIn("steps.native_cache.outputs.cache-hit == 'true'", ids['native_check']['env']['EXACT_HIT'])
        self.assertEqual(ids['native_check']['if'], "steps.old.outputs.key != ''")
        def command(key):
            return next(step for step in steps if key in step.get('run', ''))
        self.assertEqual(command('/tests/run_integration_candidate.py')['if'],
                         "steps.native_check.outputs.reused != 'true'")
        for key in ('/ci/build_web.py', '--prepare-side old'):
            self.assertNotIn('if', command(key))
        self.assertEqual(jobs['compatibility']['strategy']['matrix']['case'],
                         ['old_opened_after_new', 'already_open_old'])
