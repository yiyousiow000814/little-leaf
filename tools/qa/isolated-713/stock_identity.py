"""Run ONLY in a future independently authorized broker (not the browser). No fetch or execution; never extracts game assets."""
from pathlib import Path
import hashlib,json,sys
REPO='yiyousiow000814/little-leaf';COMMIT='b13721c2185998852c4a6243e33a34606b8b0a9e';TREE='8cb7a07f729ebfceffb5b14b6df4ad7b609ad048';RUN=51098324463;ART=17564027127;SHA='b95c3228ba4284d171e43369df5c5fab6522c8311cd5373f8ab891e4523924cb';BYTES=177897873
def bound(r,a,c,n,d):
 if not(r['repository']['full_name']==REPO and r['id']==RUN and r['run_attempt']==1 and r['status']=='completed' and r['conclusion']=='success' and r['head_branch']=='main' and r['head_sha']==COMMIT and c['sha']==COMMIT and c['tree']['sha']==TREE and a['id']==ART and a['name']==f'little-leaf-web-{COMMIT}-1' and a['workflow_run']['id']==RUN and a['workflow_run']['head_sha']==COMMIT and a['expired'] is False and a['digest']=='sha256:'+SHA and a['size_in_bytes']==n==BYTES and d==SHA):raise ValueError('source, run, expiry or downloaded archive mismatch')
 return {'stockVerified':True,'stockCommit':COMMIT,'stockTree':TREE,'stockRun':RUN,'stockAttempt':1,'stockArtifact':ART,'stockBytes':BYTES,'stockZip':SHA}
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  while x:=f.read(1048576):h.update(x)
 return h.hexdigest()
def main():
 if len(sys.argv)!=1:raise ValueError('no user-controlled inputs')
 # Independent supervisor fetches these fixed read-only GitHub records/bytes, never from a PR artifact or untrusted input reporter.
 fixed=Path('/qa/broker/official');get=lambda k:json.loads((fixed/k).read_bytes());z=fixed/'stock.zip'
 if not z.is_file() or z.is_symlink() or z.stat().st_size!=BYTES:raise ValueError('invalid archive')
 print(json.dumps(bound(get('run.json'),get('artifact.json'),get('commit.json'),z.stat().st_size,digest(z))))
if __name__=='__main__':main()
