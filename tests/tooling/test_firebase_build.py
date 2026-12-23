"""Synthetic staging checks; does not claim an engine export or publish."""
import sys, tempfile, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from build.project_layout import render_shell
from build.build_firebase import stage, ROOT, entry_styles
from build.build_web import sha256
with tempfile.TemporaryDirectory() as d:
    d=Path(d);build=d/'build';(build/'web').mkdir(parents=True)
    shell=render_shell(ROOT/'platform/web/little_leaf_shell.html').decode('utf-8').replace('$GODOT_URL','index.js')
    (build/'web/index.html').write_text(shell);(build/'web/release-manifest.json').write_text(json.dumps({'source_commit':'synthetic-commit','source_tree':'synthetic-tree','workflow_run':'local','version':'0.1.10','files':{'index.html':{'sha256':sha256(build/'web/index.html'),'bytes':(build/'web/index.html').stat().st_size}}}))
    config={'apiKey':'synthetic-public-key','authDomain':'demo-little-leaf.firebaseapp.com','projectId':'demo-little-leaf','appId':'synthetic-app-id'}
    stage(build,d/'out',config)
    result=(d/'out/public/index.html').read_text()
    assert '__littleLeafFirebaseReady.then(() => window.__littleLeafVault.boot())' in result
    assert result.index('window.__littleLeafFirebaseReady =') < result.index('<script src="index.js">')
    assert 'localBinding:true' not in result
    assert not (d/'out/public/little_leaf_google_binding.js').exists()
    stage(build,d/'binding',config,local_binding=True)
    preview=(d/'binding/public/index.html').read_text()
    assert 'localBinding:true' in preview
    for module in ('little_leaf_google_binding.js','little_leaf_google_binding_ui.js','little_leaf_local_google_entry.js'):
        assert preview.index(module)<preview.index('window.__littleLeafFirebaseReady =')
        assert (d/'binding/public'/module).read_bytes()==(ROOT/'platform/web'/module).read_bytes()
    assert (build/'web/index.html').read_text()==shell
    assert not (d/'out/itch-entry').exists()
    assert result.count('<style>'+entry_styles()+'</style>') == 1
    assert '.leaf-account' in result and 'SIL OPEN FONT LICENSE' in result
    assert 'id="itch-release-entry"' not in result
    marker=json.loads((d/'out/public/hosting-release.json').read_text());assert marker['source_commit']=='synthetic-commit';assert marker['ci_run_id']=='local'
    assert not (d/'out/public/release-manifest.json').exists()
    assert 'firebase-firestore' in (d/'out/public/little_leaf_firebase.js').read_text()
    assert 'authVerificationOnly' not in result
    origin='https://demo-little-leaf--itch-embed-test-fixture.web.app'
    stage(build,d/'auth-only',config,trusted_itch_origin=origin,auth_verification_only=True)
    assert '"authVerificationOnly": true' in (d/'auth-only/public/index.html').read_text()
    diagnostic=(d/'auth-only/public/index.html').read_text()
    assert '<script src=' not in diagnostic
    assert 'new Engine' not in diagnostic and 'GODOT_CONFIG' not in diagnostic
    assert '__littleLeafVault' not in diagnostic and '__littleLeafPreferences' not in diagnostic
    try:stage(build,d/'unsafe-auth-only',config,auth_verification_only=True)
    except ValueError:pass
    else:raise AssertionError('auth verification accepted outside trusted preview')
    assert not (d/'unsafe-auth-only').exists()
    try:stage(build,d/'invalid',{**config,'authDomain':'evil.test'})
    except ValueError:pass
    else:raise AssertionError('wrong auth domain accepted')
print('Firebase staging synthetic checks passed; default Web source unchanged')
