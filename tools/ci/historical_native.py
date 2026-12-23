"""Reusable native test evidence for the immutable wall-format-1 client.

Only the old test process is reusable. Always rebuild the Web package,
verify its packed smoke and produce native layout data in this attempt.
"""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sys

COMMIT = '9110ebd9a2d6cbf4d2af303be0e244e660c0f7fc'
LOCK = '529627e9b964f98b417220ebde30d60388531fc53fc0b1fbad19fa4eb427fc70'
# Digest of every name and every byte in the old engine evidence directory,
# modulo the sandbox nonce and per-process elapsed seconds. Both approved
# inputs ran all 189358 checks. Keep the variant with its exact leak warning
# distinct rather than ignoring diagnostics. See tools/README.md for sources.
SOURCES = {
    '188b5b2edb2bae04682de31eece223855a003ef1c70784169afc779948225255': '51380228257',
    '78529b9800e67a9910ed2da71f7d5827adf71a827999922855d393798e51ae2e': '51459296977',
}


def digest(files):
    entries = {}
    for name, data in files.items():
        if name == 'summary.json':
            data = re.sub(rb'("seconds": )[0-9]{1,3}\.[0-9]{1,2}(?=,)', rb'\g<1>0', data)
        elif name in ('test_starter_geometry.log', 'intro-lifecycle.json', 'test_intro_lifecycle_headless.log'):
            data = re.sub(rb'/integration-saveguard-[a-z0-9_]{8}/', b'/integration-saveguard-*/', data)
        entries[name] = hashlib.sha256(data).hexdigest()
    return hashlib.sha256(json.dumps(entries, sort_keys=True).encode()).hexdigest()


def verified(folder):
    # Treat even an exact cache-key match as untrusted. Never copy links,
    # execute cached code, or mix partial data with a fresh run.
    if folder.is_symlink() or not folder.is_dir():
        return None
    files = {}
    try:
        for path in folder.iterdir():
            if (len(files) >= 51 or path.is_symlink() or not path.is_file()
                    or path.stat().st_size > 65536):
                return None
            files[path.name] = path.read_bytes()
    except OSError:
        return None
    return files if digest(files) in SOURCES else None


def copy_evidence(files, destination):
    destination.mkdir()
    for name, data in files.items():
        (destination / name).write_bytes(data)


def main():
    root = Path(os.environ['RUNNER_TEMP'])
    cache = root / 'old-engine-reuse'
    evidence = root / 'old-engine-evidence'
    if sys.argv[1] == 'key':
        if hashlib.sha256(Path('tools/ci/toolchain.json').read_bytes()).hexdigest() != LOCK:
            return
        if Path('.compatibility-old/ci/toolchain.json').read_bytes() != Path('tools/ci/toolchain.json').read_bytes():
            raise ValueError('Historical toolchain lock mismatch')
        week = datetime.now(timezone.utc).strftime('%G-%V')
        version = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
            print(f'key=wall-native-{COMMIT}-{LOCK}-{version}-{week}', file=output)
        return
    if sys.argv[1] == 'restore':
        files = verified(cache) if os.environ.get('EXACT_HIT') == 'true' else None
        if files:
            copy_evidence(files, evidence)
        with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
            print('reused=' + ('true' if files else 'false'), file=output)
        return
    if sys.argv[1] != 'record':
        raise ValueError('Expected restore or record')
    reused = os.environ['REUSED'] == 'true'
    files = verified(evidence)
    if reused and not files:
        raise ValueError('Restored native evidence changed before export completed')
    if files and not reused and not cache.exists() and not cache.is_symlink():
        copy_evidence(files, cache)
        with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
            print('seed=true', file=output)
    fingerprint = digest(files) if files else None
    provenance = {
        'old_commit': COMMIT, 'lock_sha256': LOCK,
        'native_reused': reused, 'canonical_native_sha256': fingerprint,
        'reference_main_run': SOURCES.get(fingerprint),
        'native_report_sha256': hashlib.sha256((evidence / 'summary.json').read_bytes()).hexdigest(),
        'export_run': os.environ['GITHUB_RUN_ID'], 'export_attempt': os.environ['GITHUB_RUN_ATTEMPT'],
    }
    target = root / 'old-web-build/evidence/historical-native.json'
    target.write_text(json.dumps(provenance, indent=2) + '\n')
    print('Historical native evidence:', provenance)


if __name__ == '__main__':
    main()
