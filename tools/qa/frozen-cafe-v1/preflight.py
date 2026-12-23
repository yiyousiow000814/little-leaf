"""Read-only pre-publication inspection for an independent trusted publisher. No callable consent or marker writer."""
from frozen_gate import *
def inspect_candidate(rd,k,bind,expected_repo,expected_workflow,scope,template,src,seal):
 need(sha(k) and sha(bind) and nat(expected_repo) and nat(expected_workflow) and expected_workflow not in RETIRED and scope in ('FROZEN_ONLY','REQUIRE_MATCHING_INPUT_CLOSURE'))
 metadata=rd.repository();need(metadata['full_name']==REPO and nat(metadata['id']) and metadata['id']==expected_repo and metadata['default_branch']=='main')
 owner=metadata['owner'];need(owner['type']=='User' and owner['login']==REPO.split('/')[0] and nat(owner['id']) and owner['id']==OWNER_ID)
 live=rd.branch();p=live['commit']['sha'];need(sha(p) and live['name']=='main' and live['protected'] is True)
 w=rd.workflow(W);need(nat(w['id']) and w['id']==expected_workflow and w['path']==W and w['state']=='active' and rd.unused(w['id']))
 g=Graph(rd,p);wc,bc,m=g.projection(p,CONT);need(m is None and template.count(b'__LITERAL_K__')==1 and wc==blob(template.replace(b'__LITERAL_K__',k.encode('ascii'))))
 bb=rd.raw(bc);b=readobj(bb);need(set(b)==B_KEYS and canon(b)==bb and b['schema']=='LL-frozen-register-1' and b['state']=='BOUND')
 need(nat(b['repo']) and nat(b['workflow']) and nat(b['publisher_id']) and b['publisher_id']==owner['id'] and b['repo']==expected_repo and b['workflow']==expected_workflow and b['path']==W and b['source']==S and b['k']==k and (b['pck'],b['seal'],b['descriptor'])==(PACK,SEAL,DESC) and re.fullmatch('[a-f0-9]{32}',b['nonce']))
 r=b['registration'];need(len({k,r,bind,S})==4 and sha(r) and g.c(r)['tree']['sha']==b['registration_tree'])
 def local(c,changes):
  a=g.parent(c);delta(g.c(a)['tree']['sha'],g.c(c)['tree']['sha'],changes,lambda t:rd.t(t)[0]);return a
 rp=local(r,{W:(None,wc),BIND:(None,blob(INERT))});bp=local(bind,{BIND:(blob(INERT),bc)})
 g.equal_history(k,rp,CONT,(None,None,None));g.equal_history(r,bp,CONT,(wc,blob(INERT),None));g.equal_history(bind,p,CONT,(wc,bc,None))
 actual=rd.commit(S);need(actual['tree']['sha']==ST and actual['parents']==[{'sha':SP}]);source_at(src,seal,lambda t:rd.t(t)[0])
 closure=src['immutable_production_blobs']|src['other_source_anchors'];drift=[n for n,h in sorted(closure.items()) if g.field(g.c(p)['tree']['sha'],n)!=h]
 need(not drift or scope=='FROZEN_ONLY')
 # Reserve slack for prospective marker commit, one changed directory chain, marker bytes and optional page.
 need(rd.calls<=47 and len(rd.treer)<=42 and g.pages<=2)
 return dict(state='PREFLIGHT_ONLY_NOT_AUTHORIZED',current_parent=p,k=k,r=r,b=bind,source=S,workflow=w['id'],drift=drift)

def inspect_unbound(rd,k,r,repo,workflow,template):
 """Trusted human publisher's separate observation BEFORE B. Returns an observation only; never generate binding/marker."""
 need(sha(k) and sha(r) and k!=r and nat(repo) and nat(workflow) and workflow not in RETIRED)
 z=rd.repository();owner=z['owner'];need(z['full_name']==REPO and z['default_branch']=='main' and nat(z['id']) and z['id']==repo and owner['type']=='User' and owner['id']==OWNER_ID and nat(owner['id']) and owner['login']==REPO.split('/')[0])
 v=rd.branch();p=v['commit']['sha'];need(v['name']=='main' and v['protected'] is True and sha(p))
 w=rd.workflow(W);need(w['path']==W and w['state']=='active' and nat(w['id']) and w['id']==workflow and rd.unused(workflow))
 g=Graph(rd,p);rp=g.parent(r);need(template.count(b'__LITERAL_K__')==1);wc=blob(template.replace(b'__LITERAL_K__',k.encode('ascii')))
 delta(g.c(rp)['tree']['sha'],g.c(r)['tree']['sha'],{W:(None,wc),BIND:(None,blob(INERT))},lambda t:rd.t(t)[0])
 g.equal_history(k,rp,CONT,(None,None,None));g.equal_history(r,p,CONT,(wc,blob(INERT),None))
 return dict(state='INERT_ZERO_RUNS_OBSERVED_NO_GRANT',k=k,r=r,rtree=g.c(r)['tree']['sha'],parent=p,repo=repo,publisher=OWNER_ID,workflow=workflow,path=W)

def bounded_prebinding(*args):
 from entry import admission_clock
 with admission_clock():return inspect_unbound(*args)
def bounded_preapproval(*args):
 from entry import admission_clock
 with admission_clock():return inspect_candidate(*args)
