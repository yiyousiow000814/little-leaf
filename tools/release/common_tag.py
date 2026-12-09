"""One immutable tag qualification and release plan for the existing Web routes.

Read-only GitHub/Git access; no platform credential, upload, dispatch or deploy.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from release.firebase_release_event import artifact_for, extract_tree, peel
from release.firebase_release_gate import require, trusted_run, REPOSITORY
from qualification.artifacts import sha256, validate_export_inventory
from qualification.reuse_main_ci import GitHub, bind_package, require_jobs, download_release_artifact, extract, resolve
from release.release_metadata import NORMAL_RELEASE, RELEASE, version
from release.desktop_archive import source_toolchain
from release.unified_plan import REQUIRED, qualified_desktop, select_desktop, tag_object, validate_plan
from release.release_authority import (MAX_BYTES, SCHEMA, authorize, authorize_tag, canonical,
                                       signed_tag_scope, tag_annotation, tag_scope)

WORKFLOW = '.github/workflows/ci.yml'
STATUS = 'common-tag-qualified'
ROOT = Path(__file__).resolve().parents[2]


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], text=True).strip()


def chronology(root, source, main='FETCH_HEAD'):
    require(re.fullmatch('[0-9a-f]{40}', source or ''), 'Full source identity required')
    require(git(root, 'rev-parse', '--is-shallow-repository') == 'false', 'Complete source history required')
    require(source in git(root, 'rev-list', '--first-parent', main).splitlines(),
            'Tagged source must be on main first-parent history')
    chain = list(reversed(git(root, 'rev-list', '--first-parent', source).splitlines()))
    require(chain and chain[-1] == source and len(chain) <= 9007199254740991,
            'Complete immutable source chain required')
    return {'kind': 'main-first-parent', 'repository': REPOSITORY, 'anchor': chain[0],
            'sequence': len(chain), 'chain_sha256': hashlib.sha256(('\n'.join(chain)+'\n').encode()).hexdigest()}


def valid_order(order):
    return (isinstance(order, dict) and set(order) == {'kind','repository','anchor','sequence','chain_sha256'}
            and order['kind'] == 'main-first-parent' and order['repository'] == REPOSITORY
            and type(order['sequence']) is int and 0 < order['sequence'] <= 9007199254740991
            and isinstance(order['anchor'],str) and re.fullmatch('[0-9a-f]{40}', order['anchor'])
            and isinstance(order['chain_sha256'],str) and re.fullmatch('[0-9a-f]{64}', order['chain_sha256']))


def require_common_jobs(jobs, run, attempt):
    matches = [job for job in jobs if job.get('name') == 'common_tag']
    require(len(matches) == 1 and matches[0].get('conclusion') == 'success'
            and matches[0].get('status') == 'completed'
            and matches[0].get('run_id') == run and matches[0].get('run_attempt') == attempt,
            'Exact common qualification job must pass')
    require(all(job.get('status') == 'completed' and
                (job is matches[0] or job.get('conclusion') == 'skipped') for job in jobs),
            'Common qualification must be independent of platform jobs')


def release_plan(receipt):
    """Bind the supported routes to common evidence, before any delivery gates."""
    return {
        'release_tag': receipt['release_tag'],
        'source_commit': receipt['source_commit'],
        'source_tree': receipt['source_tree'],
        'evidence': {
            'main_artifact_digest': receipt['qualification']['artifact_digest'],
            'web_manifest_sha256': receipt['web_manifest_sha256'],
            'packed_startup_log_sha256': receipt['packed_startup_log_sha256'],
        },
        'targets': {
            'web-itch': 'platform-gates-required',
            'web-firebase': 'platform-gates-required',
            'windows-x64': 'unavailable',
            'macos': 'unavailable',
            'linux': 'unavailable',
        },
    }


def require_unused_tag(api, tag):
    try:
        api.read('git/ref/tags/' + tag)
    except HTTPError as error:
        if error.code == 404:
            return
        raise
    raise ValueError('Proposed release tag already exists')


def pre_tag_scope(api, root, tag):
    require(bool(re.fullmatch('v'+NORMAL_RELEASE, tag)), 'Provide an approved stable version proposal')
    source = git(root, 'rev-parse', 'HEAD'); tree = git(root, 'rev-parse', 'HEAD^{tree}')
    require(not git(root, 'status', '--porcelain', '--untracked-files=no')
            and api.read('git/commits/'+source)['tree']['sha'] == tree
            and api.read(f'compare/{source}...main').get('status') in {'ahead', 'identical'},
            'Pre-tag approval requires the exact clean integrated source and tree')
    chronology(root, source)
    require_unused_tag(api, tag)
    value = version(root, tag, source_commit=source)
    notes = json.loads((root/'game/data/release_notes.json').read_text())
    require(notes.get('prerelease', False) is False, 'Unified stable approval cannot authorize a Preview')
    run, artifact = resolve(api, source, wait_seconds=0)
    with tempfile.TemporaryDirectory(prefix='little-leaf-pre-tag-') as scratch:
        web = Path(scratch)/'web'
        extract(download_release_artifact(api, artifact), artifact['digest'].removeprefix('sha256:'), web)
        bind_package(web, root, source, tree, run, tag)
        web_manifest_sha = sha256(web/'release-manifest.json')
    cutoff = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    desktop = select_desktop(api, source, cutoff)
    require_unused_tag(api, tag)
    return tag_scope({
        'release_tag': tag, 'version': value, 'source_commit': source, 'source_tree': tree,
        'release_plan': {'channel': 'stable', 'toolchain_sha256': source_toolchain(root), 'desktop': desktop},
        'qualification': {'qualification_run_id': run['id'], 'qualification_attempt': run['run_attempt'],
                          'artifact_id': artifact['id'], 'artifact_digest': artifact['digest'],
                          'qualified_manifest_sha256': web_manifest_sha},
    })


def approved_suppliers(root, tag, source, environment, *, api=None):
    carrier = git(root, 'for-each-ref', '--format=%(contents:subject)', 'refs/tags/'+tag)
    if carrier != SCHEMA and environment.get('UNIFIED_RELEASE') != 'enabled':
        return None
    api = api or GitHub(environment.get('GH_TOKEN', ''))
    object_sha = tag_object(api, tag, source)
    require(git(root, 'rev-parse', 'refs/tags/'+tag) == object_sha, 'Local and remote tag objects differ')
    require(re.fullmatch('[1-9][0-9]*', environment.get('GITHUB_RUN_ID', '')),
            'Expected the original GitHub tag run')
    run_id = int(environment['GITHUB_RUN_ID'])
    run = api.read(f'actions/runs/{run_id}/attempts/1')
    require(run.get('head_sha') == source and run.get('head_branch') == tag
            and run.get('id') == run_id and run.get('run_attempt') == 1
            and run.get('event') == 'push' and run.get('path') == WORKFLOW
            and run.get('head_repository', {}).get('full_name') == REPOSITORY
            and run.get('repository', {}).get('full_name') == REPOSITORY, 'Unexpected tag creation run')
    scope, digest = signed_tag_scope(api, object_sha, tag, source, run)
    require(scope.get('source_tree') == git(root, 'rev-parse', 'HEAD^{tree}'),
            'Approved tree differs from the source checkout')
    return scope, digest, run['created_at'], object_sha


def create(folder, root, tag, environment):
    source = git(root, 'rev-parse', 'HEAD'); tree = git(root, 'rev-parse', 'HEAD^{tree}')
    require(bool(tag) and environment.get('GITHUB_REPOSITORY') == REPOSITORY
            and environment.get('GITHUB_EVENT_NAME') == 'push'
            and environment.get('GITHUB_REF') == 'refs/tags/'+tag
            and environment.get('GITHUB_SHA') == source
            and environment.get('GITHUB_RUN_ATTEMPT') == '1'
            and environment.get('RELEASE_TAG_CREATED') == 'true'
            and re.fullmatch('[1-9][0-9]*', environment.get('GITHUB_RUN_ID','')),
            'Only the original immutable tag creation may qualify')
    require(not (folder/'common.json').exists(), 'Existing common receipt cannot be replaced')
    q = json.loads((folder/'qualification.json').read_text())
    manifest = validate_export_inventory(folder/'web')
    require(q == manifest.get('release_reuse') and q.get('tag') == tag
            and q.get('source_commit') == source and q.get('source_tree') == tree
            and re.fullmatch('sha256:[0-9a-f]{64}', q.get('artifact_digest', ''))
            and q.get('version') == version(root, tag, source_commit=source)
            and q.get('mandatory_gate_success') is True and q.get('packed_startup') == 'passed'
            and q.get('qualified_payload_unchanged') is True and (folder/'packed-startup.log').is_file(),
            'Complete exact-main qualification and final startup required')
    receipt = {'schema_version':2, 'status':STATUS, 'repository':REPOSITORY, 'workflow':WORKFLOW,
        'common_run_id':int(environment['GITHUB_RUN_ID']), 'common_attempt':1,
        'release_tag':tag, 'source_commit':source, 'source_tree':tree, 'version':q['version'],
        'release_order':chronology(root, source), 'qualification':q,
        'web_manifest_sha256':sha256(folder/'web/release-manifest.json'),
        'packed_startup_log_sha256':sha256(folder/'packed-startup.log'),
        'tag_creation_event':True, 'platform_publication_required':False}
    receipt['release_plan'] = release_plan(receipt)
    approved = approved_suppliers(root, tag, source, environment)
    if approved:
        notes = json.loads((root/'game/data/release_notes.json').read_text())
        require(notes.get('prerelease', False) is False and '-pre.' not in tag,
                'Unified Preview is unavailable until isolated Web routes are approved')
        scope, digest, cutoff, object_sha = approved
        desktop = scope['desktop']
        receipt['schema_version'] = 3
        receipt['release_plan'].update(
            tag_object=object_sha, channel='stable', required_targets=list(REQUIRED),
            toolchain_sha256=source_toolchain(root),
            desktop=qualified_desktop(api, source, cutoff, desktop['run_id'], desktop['attempt']),
            targets=dict.fromkeys(REQUIRED, 'platform-gates-required'),
        )
        validate_plan(receipt['release_plan'])
        require(canonical(scope) == canonical(tag_scope(receipt)),
                'Tag approval differs from the independently observed release scope')
        receipt['pre_tag_approval_sha256'] = digest
    (folder/'common.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    return receipt


def authenticate(api, receipt, run_id):
    return _authenticate(api, receipt, run_id, desktop_custody=False)


def _authenticate(api, receipt, run_id, *, desktop_custody):
    schema = receipt.get('schema_version')
    require(type(schema) is int and schema in (1, 2, 3) and receipt.get('status') == STATUS
            and receipt.get('repository') == REPOSITORY and receipt.get('workflow') == WORKFLOW
            and receipt.get('common_run_id') == run_id and type(run_id) is int and run_id > 0
            and type(receipt.get('common_attempt')) is int and receipt['common_attempt'] == 1 and receipt.get('tag_creation_event') is True
            and receipt.get('platform_publication_required') is False and valid_order(receipt.get('release_order')),
            'Unsupported common qualification receipt')
    tag = receipt['release_tag']; source = receipt['source_commit']
    require(isinstance(tag,str) and re.fullmatch('v'+RELEASE,tag)
            and tag == 'v'+receipt.get('version','') and re.fullmatch('[0-9a-f]{40}',source or '')
            and ('-pre.' not in tag or tag.rsplit('.',1)[1] == source[:8]), 'Tag/source/version binding differs')
    run = api.read(f'actions/runs/{run_id}/attempts/1')
    trusted_run(run, WORKFLOW, ('push',))
    workflow=api.read('actions/workflows/ci.yml')
    require(workflow.get('path')==WORKFLOW and workflow.get('state')=='active'
            and run.get('workflow_id')==workflow.get('id'), 'Common workflow identity differs')
    require(run['id'] == run_id and run['run_attempt'] == 1 and run.get('head_branch') == tag
            and run['head_sha'] == source and peel(api,tag) == source
            and api.read('git/commits/'+source)['tree']['sha'] == receipt['source_tree'],
            'Immutable tag/common attempt source differs')
    require_common_jobs(api.pages(f'actions/runs/{run_id}/attempts/1/jobs','jobs'),run_id,1)
    require(api.read(f'compare/{source}...main').get('status') in {'ahead','identical'},
            'Common source no longer belongs to main history')
    q=receipt['qualification']
    require(type(q.get('schema_version')) is int and q['schema_version']==1 and q.get('repository')==REPOSITORY
        and q.get('workflow')==WORKFLOW and all(type(q.get(k)) is int and q[k]>0 for k in ['qualification_run_id','qualification_attempt','artifact_id'])
        and re.fullmatch('sha256:[0-9a-f]{64}',q.get('artifact_digest',''))
        and re.fullmatch('[0-9a-f]{64}',q.get('qualified_manifest_sha256','')),
        'Complete immutable original qualification identity required')
    original=api.read(f"actions/runs/{q['qualification_run_id']}/attempts/{q['qualification_attempt']}")
    trusted_run(original,WORKFLOW,('push','workflow_dispatch'))
    require(original.get('head_branch') == 'main' and original['head_sha'] == source
            and original['run_attempt'] == q['qualification_attempt']
            and q.get('source_commit') == source and q.get('source_tree') == receipt['source_tree']
            and q.get('version') == receipt['version'] and q.get('tag') == tag
            and q.get('mandatory_gate_success') is True and q.get('packed_startup') == 'passed'
            and q.get('qualified_payload_unchanged') is True, 'Original exact-main qualification differs')
    require_jobs(api.pages(f"actions/runs/{original['id']}/attempts/{original['run_attempt']}/jobs",'jobs'))
    if not desktop_custody:
        artifact=api.read(f"actions/artifacts/{q['artifact_id']}")
        require(artifact.get('expired') is False and artifact.get('digest') == q['artifact_digest']
                and artifact.get('name') == f"little-leaf-web-{source}-{q['qualification_attempt']}"
                and artifact.get('workflow_run',{}).get('id') == original['id']
                and artifact['workflow_run'].get('head_sha') == source,
                'Original immutable qualification archive differs or expired')
    if schema == 1:
        # Existing immutable receipts remain usable for the authorized Web retries.
        require('release_plan' not in receipt, 'Legacy common receipt cannot contain a release plan')
    else:
        require(all(isinstance(receipt.get(key), str) and re.fullmatch('[0-9a-f]{64}', receipt[key])
                    for key in ('web_manifest_sha256', 'packed_startup_log_sha256')), 'Release plan is missing exact common evidence')
        expected = release_plan(receipt)
        plan = receipt.get('release_plan')
        if schema == 2:
            require(plan == expected, 'Release plan differs from historical common evidence')
        else:
            validate_plan(plan)
            expected['targets'] = dict.fromkeys(REQUIRED, 'platform-gates-required')
            require(all(plan.get(key) == value for key, value in expected.items())
                    and tag_object(api, tag, source) == plan['tag_object'],
                    'Unified release plan differs from immutable tag and source evidence')
            require(authorize_tag(api, receipt, run) == receipt.get('pre_tag_approval_sha256'),
                    'Unified receipt lacks its authenticated pre-tag approval')
    return run, original


def consume(api, run_id, output):
    # The event identifies ONE original run. No newest-run or artifact-name fallback.
    require(type(run_id) is int and run_id > 0, 'Exact common run required')
    run=api.read(f'actions/runs/{run_id}/attempts/1')
    trusted_run(run,WORKFLOW,('push',))
    artifact=artifact_for(api,run,'little-leaf-common-release-'+run['head_sha']+'-1')
    extract_tree(download_release_artifact(api,artifact),artifact['digest'],output)
    receipt=json.loads((output/'common.json').read_text())
    _, original=authenticate(api,receipt,run_id)
    manifest=validate_export_inventory(output/'web')
    require(sha256(output/'web/release-manifest.json') == receipt['web_manifest_sha256']
            and sha256(output/'packed-startup.log') == receipt['packed_startup_log_sha256']
            and json.loads((output/'qualification.json').read_text()) == receipt['qualification']
            and manifest.get('release_reuse') == receipt['qualification'], 'Common package payload differs')
    expected={'common.json','qualification.json','packed-startup.log'}|{'web/'+name for name in manifest['files']}|{'web/release-manifest.json'}
    require({p.relative_to(output).as_posix() for p in output.rglob('*') if p.is_file()} == expected,
            'Unexpected common package files')
    selection={'kind':STATUS, 'source_commit':receipt['source_commit'], 'source_tree':receipt['source_tree'],
        'release_tag':receipt['release_tag'], 'qualification':receipt['qualification'],
        'common':receipt, 'common_origin':{'run':run,'artifact':artifact},
        'release_run_id':run_id}
    (output/'selection.json').write_text(json.dumps(selection,indent=2)+'\n',encoding='utf-8')
    return selection


def prepare_desktop_custody_common(api, run_id, output):
    """Produce a reviewable common snapshot while the original packet is available."""
    selected = consume(api, run_id, output)
    receipt = selected['common']
    require(receipt['schema_version'] == 3, 'Desktop custody requires a unified release')
    snapshot = canonical({'schema': 'little-leaf-desktop-custody-common-v1',
                          'receipt': receipt, 'artifact': selected['common_origin']['artifact']})
    return snapshot, desktop_custody_common_scope(snapshot, receipt, selected['common_origin']['artifact'])


def desktop_custody_common_scope(snapshot, receipt, artifact):
    return {'operation': 'read-desktop-custody-common',
            'snapshot_sha256': hashlib.sha256(snapshot).hexdigest(),
            'common_run_id': receipt['common_run_id'], 'common_artifact_id': artifact['id'],
            'common_artifact_digest': artifact['digest'], 'release_tag': receipt['release_tag'],
            'tag_object': receipt['release_plan']['tag_object'],
            'source_commit': receipt['source_commit'], 'source_tree': receipt['source_tree']}


def consume_desktop_custody_common(api, snapshot, approval):
    """Reauthenticate a signed archival receipt for desktop recovery only.

    The scoped approval pins the snapshot captured by the live consumer. Ref,
    workflow, attempt, jobs and the original pre-tag signature are still
    checked. This path supplies no Web bytes or live Web qualification.
    """
    require(type(snapshot) is bytes and 0 < len(snapshot) <= 128 * 1024,
            'Expected bounded desktop custody common snapshot')
    data = json.loads(snapshot)
    require(isinstance(data, dict) and canonical(data) == snapshot
            and set(data) == {'schema', 'receipt', 'artifact'}
            and data['schema'] == 'little-leaf-desktop-custody-common-v1',
            'Unrecognized desktop custody common snapshot')
    receipt, artifact = data['receipt'], data['artifact']
    require(isinstance(receipt, dict) and receipt.get('schema_version') == 3
            and isinstance(artifact, dict) and type(artifact.get('id')) is int and artifact['id'] > 0
            and isinstance(artifact.get('digest'), str) and re.fullmatch(r'sha256:[0-9a-f]{64}', artifact['digest']),
            'Archived common identity is incomplete')
    scope = desktop_custody_common_scope(snapshot, receipt, artifact)
    authorize(*approval, stage='publish', expected_scope=scope, now=datetime.now(timezone.utc))
    run, _ = _authenticate(api, receipt, receipt['common_run_id'], desktop_custody=True)
    require(artifact.get('name') == 'little-leaf-common-release-' + run['head_sha'] + '-1'
            and artifact.get('workflow_run', {}).get('id') == run['id']
            and artifact['workflow_run'].get('head_sha') == run['head_sha'],
            'Archived common artifact belongs to another run or source')
    return {'kind': 'desktop-custody-common', 'common': receipt,
            'common_origin': {'run': run, 'artifact': artifact}}


def verify_local(root, folder, selection, api):
    receipt=selection['common']; _,run=authenticate(api,receipt,receipt['common_run_id'])
    require(git(root,'rev-parse','HEAD') == receipt['source_commit']
            and git(root,'rev-parse','HEAD^{tree}') == receipt['source_tree']
            and not git(root,'status','--porcelain','--untracked-files=no'), 'Exact unchanged source checkout required')
    require(chronology(root,receipt['source_commit']) == receipt['release_order'], 'Source chronology differs')
    require(sha256(folder/'web/release-manifest.json') == receipt['web_manifest_sha256'], 'Common manifest changed')
    return bind_package(folder/'web',root,receipt['source_commit'],receipt['source_tree'],run,receipt['release_tag'])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['create','consume','verify','pre-tag'])
    parser.add_argument('--folder',type=Path,required=True)
    parser.add_argument('--tag',default='');parser.add_argument('--run',type=int)
    parser.add_argument('--source-root',type=Path,default=ROOT)
    parser.add_argument('--approval',type=Path);parser.add_argument('--signature',type=Path)
    args=parser.parse_args()
    if args.mode == 'create':result=create(args.folder,args.source_root,args.tag,os.environ)
    else:
        api=GitHub(os.environ.get('GH_TOKEN',''))
        if args.mode == 'pre-tag':
            scope = pre_tag_scope(api,args.source_root,args.tag)
            args.folder.mkdir(parents=True, exist_ok=False)
            (args.folder/'scope.json').write_bytes(canonical(scope))
            if args.approval or args.signature:
                require(args.approval and args.signature and args.approval.stat().st_size <= MAX_BYTES
                        and args.signature.stat().st_size <= MAX_BYTES, 'Provide both bounded approval files')
                raw, signature = args.approval.read_bytes(), args.signature.read_bytes()
                authorize(raw, signature, stage='pre-tag', expected_scope=scope, now=datetime.now(timezone.utc))
                require_unused_tag(api,args.tag)
                (args.folder/'annotation.txt').write_bytes(tag_annotation(raw,signature).encode('ascii'))
            print('Pre-tag review evidence written; no Git ref created')
            return
        if args.mode == 'consume':result=consume(api,args.run,args.folder)
        else:result=verify_local(args.source_root,args.folder,json.loads((args.folder/'selection.json').read_text()),api)
    if os.environ.get('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'],'a') as stream:
            for key,value in {'source_sha':result['source_commit'],'release_tag':result.get('release_tag',args.tag)}.items():stream.write(f'{key}={value}\n')
    print('Exact common qualification verified; no platform operation performed')


if __name__ == '__main__':main()
