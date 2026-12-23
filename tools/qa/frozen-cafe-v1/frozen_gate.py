"""Admission from observed GitHub event + REST data; no marker writer, workflow registrar or fallback."""
import hashlib,json,math,re
from gate726 import S,ST,SP,REPO,PACK,SEAL,DESC,need,blob,sha,nat,readobj,canon,delta,source_at,nowsec
from provider import Graph
W='.github/workflows/frozen-cafe-lifecycle-v1-once.yml'
BIND='qa-control/frozen-cafe-v1/registration.json'
MARK='.qualification/frozen-cafe-v1/explicit-one-time-approval'
CONT=(W,BIND,MARK)
INERT=b'{"schema":"LL-frozen-register-1","state":"UNREGISTERED"}\n'
OWNER_ID=174953101
RETIRED=frozenset([464666370,464992886,465457560])
SCOPE='one isolated frozen synthetic lifecycle and ordering correctness check; no fps or deploy'
B_KEYS=set('schema state repo publisher_id workflow path k registration registration_tree source pck seal descriptor nonce'.split())
M_KEYS=set('schema scope repo publisher_id workflow path k registration registration_tree binding binding_tree source pck seal descriptor nonce permission issued expires'.split())
def envcheck(env,e,k):
 c,p=e['after'],e['before'];need(sha(c) and sha(p) and p!=c and sha(k) and k not in (c,p))
 need(env['GITHUB_EVENT_NAME']=='push' and env['GITHUB_REPOSITORY']==REPO and env['GITHUB_REF']=='refs/heads/main' and env['GITHUB_REF_PROTECTED']=='true' and env['RUNNER_ENVIRONMENT']=='github-hosted' and env['RUNNER_ARCH']=='X64' and env['RUNNER_OS']=='Linux')
 need(env['GITHUB_RUN_NUMBER']==env['GITHUB_RUN_ATTEMPT']=='1' and env['GITHUB_SHA']==env['GITHUB_WORKFLOW_SHA']==c and env['GITHUB_WORKFLOW_REF']==REPO+'/'+W+'@refs/heads/main')
 need(e['ref']=='refs/heads/main' and all(e[x] is False for x in ('forced','deleted','created')) and e['repository']['full_name']==REPO and nat(e['repository']['id']) and env['GITHUB_REPOSITORY_ID']==str(e['repository']['id']))
 owner=e['repository']['owner'];sender=e['sender']
 need(owner['type']==sender['type']=='User' and owner['login']==sender['login']==REPO.split('/')[0] and nat(owner['id']) and nat(sender['id']) and sender['id']==owner['id']==OWNER_ID and env['GITHUB_ACTOR_ID']==str(owner['id']) and env['GITHUB_ACTOR']==env['GITHUB_TRIGGERING_ACTOR']==owner['login'])
 rid=env['GITHUB_RUN_ID'];need(re.fullmatch('[1-9][0-9]{0,15}',rid) and nat(int(rid)));return int(rid)
def observed(rd,evt,env,k,clock,template,provenance,sealed):
 rid=envcheck(env,evt,k);repo=evt['repository']['id'];c,p=evt['after'],evt['before']
 run=rd.run(rid);wf=rd.workflow(W);wid=wf['id']
 need(nat(wid) and wid not in RETIRED and wf['state']=='active' and wf['path']==W and nat(run['id']) and run['id']==rid and nat(run['workflow_id']) and run['workflow_id']==wid and run['path']==W)
 need(run['repository']['full_name']==REPO and nat(run['repository']['id']) and run['repository']['id']==repo and run['event']=='push' and run['head_branch']=='main' and run['head_sha']==c and type(run['run_number']) is type(run['run_attempt']) is int and run['run_attempt']==run['run_number']==1)
 publish_id=evt['repository']['owner']['id']
 for who in (run['actor'],run['triggering_actor'],run['repository']['owner']):
  need(who['type']=='User' and nat(who['id']) and who['id']==publish_id and who['login']==REPO.split('/')[0])
 g=Graph(rd,c);need(g.parent(c)==p);wc,bc,mc=g.projection(c,CONT);need(sha(wc) and sha(bc) and sha(mc) and template.count(b'__LITERAL_K__')==1 and wc==blob(template.replace(b'__LITERAL_K__',k.encode('ascii'))))
 bb=rd.raw(bc);mb=rd.raw(mc);b=readobj(bb);m=readobj(mb)
 need(type(m) is type(b) is dict and set(b)==B_KEYS and set(m)==M_KEYS and canon(m)==mb and canon(b)==bb)
 need(b['schema']=='LL-frozen-register-1' and b['state']=='BOUND' and m['schema']=='LL-frozen-owner-grant-1' and m['scope']==SCOPE)
 for v in (b,m):
  need(nat(v['repo']) and nat(v['workflow']) and v['repo']==repo and nat(v['publisher_id']) and v['publisher_id']==publish_id and v['workflow']==wid and v['path']==W and v['source']==S and v['k']==k and (v['pck'],v['seal'],v['descriptor'])==(PACK,SEAL,DESC) and re.fullmatch('[a-f0-9]{32}',v['nonce']))
 for name in ['registration','registration_tree','nonce']:need(b[name]==m[name])
 r,bind=m['registration'],m['binding'];need(len({k,r,bind,c,S})==5 and all(sha(a) for a in [r,bind,m['registration_tree'],m['binding_tree']]))
 need(g.c(r)['tree']['sha']==m['registration_tree'] and g.c(bind)['tree']['sha']==m['binding_tree'])
 need(m['permission'] in ('FROZEN_ONLY','REQUIRE_MATCHING_INPUT_CLOSURE'))
 issued,expires=m['issued'],m['expires'];created=nowsec(run['created_at'])
 def fresh():
  now=clock();need(type(now) in (float,int) and math.isfinite(now) and nat(issued) and nat(expires) and expires==issued+600 and issued<=created<=now<min(expires,created+600))
 fresh()
 def local(z,d):
  parent=g.parent(z);delta(g.c(parent)['tree']['sha'],g.c(z)['tree']['sha'],d,lambda h:rd.t(h)[0]);return parent
 rp=local(r,{W:(None,wc),BIND:(None,blob(INERT))});need(g.field(g.c(rp)['tree']['sha'],MARK) is None)
 bp=local(bind,{BIND:(blob(INERT),bc)});need(local(c,{MARK:(None,mc)})==p)
 g.equal_history(r,bp,CONT,(wc,blob(INERT),None));g.equal_history(bind,p,CONT,(wc,bc,None))
 # The bootstrap must have preceded registration on main's primary history. Before R, no workflow/marker/binding at these paths.
 g.equal_history(k,rp,CONT,(None,None,None))
 actual=rd.commit(S);need(actual['tree']['sha']==ST and actual['parents']==[{'sha':SP}]);source_at(provenance,sealed,lambda h:rd.t(h)[0])
 closure=provenance['immutable_production_blobs']|provenance['other_source_anchors']
 drifts=[name for name,oid in sorted(closure.items()) if g.field(g.c(p)['tree']['sha'],name)!=oid]
 need(not drifts or m['permission']=='FROZEN_ONLY');fresh()
 return dict(run=rid,workflow=wid,c=c,issued=issued,expires=expires,bootstrap=k,source=S,tree=ST,binding=bind,compared_parent=p,claim='FROZEN_ONLY' if drifts else 'MATCHING_39_INPUTS_ONLY',permission=m['permission'],drift=drifts)
