"""Synthetic Git graph only. No actual project refs, provider calls or browser."""
import os, tempfile, subprocess, pathlib, json, hashlib, copy
from admission import *
from stage import lock, record, file
n=0
def check(value):
 global n
 assert value
 n+=1
def git(repo,*args):
 return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.DEVNULL).decode().strip()
def deny(fn):
 global n
 try:fn()
 except (ValueError,KeyError,subprocess.CalledProcessError):n+=1;return
 raise AssertionError("Unauthorized synthetic edge accepted")
with tempfile.TemporaryDirectory(prefix='ll-receipt-admission-') as d:
 p=pathlib.Path(d)
 git(p,'init','-b','main');git(p,'config','user.name','Offline Fixture');git(p,'config','user.email','test@example.invalid')
 (p/'base').write_text('synthetic')
 git(p,'add','base');git(p,'commit','-m','Synthetic A')
 a=git(p,'rev-parse','HEAD');at=git(p,'rev-parse','HEAD^{tree}')
 git(p,'checkout','-b',BRANCH)
 marker=permit_bytes({"schema":"LL-hosted-launch-once-v1","scope":SCOPE,"base":a,"base_tree":at,"branch":BRANCH,"lock_sha256":hashlib.sha256((pathlib.Path(__file__).parent/'lock.json').read_bytes()).hexdigest(),"max_runtime_s":45,"max_cases":1})
 f=p/PERMIT;f.parent.mkdir(parents=True);f.write_bytes(marker)
 git(p,'add',PERMIT);git(p,'commit','-m','Synthetic B');b=git(p,'rev-parse','HEAD')
 git(p,'checkout','main');git(p,'merge','--no-ff',BRANCH,'-m','Synthetic virtual merge')
 v=git(p,'rev-parse','HEAD')
 env={"GITHUB_ACTIONS":"true","RUNNER_ENVIRONMENT":"github-hosted","RUNNER_OS":"Linux","GITHUB_EVENT_NAME":"pull_request","GITHUB_RUN_ATTEMPT":"1","GITHUB_REPOSITORY":REPO,"GITHUB_HEAD_REF":BRANCH,"PLAY_LOCKED_PROVISION":"true","GITHUB_SHA":v,"GITHUB_RUN_ID":"999"}
 event={"action":"opened","repository":{"id":REPO_ID},"pull_request":{"number":1234,"commits":1,"base":{"sha":a,"ref":"main","repo":{"id":REPO_ID}},"head":{"sha":b,"ref":BRANCH,"repo":{"id":REPO_ID}}}}
 got=authorize(p,event,env,marker);check(got['source']==v and got['head']==b)
 for k in env:
  if k=='GITHUB_RUN_ID':bad='x'
  elif k=='GITHUB_SHA':bad=a
  else:bad='wrong'
  deny(lambda:authorize(p,event,{**env,k:bad},marker))
 for k,bad in [('action','synchronize'),('repository',{'id':0})]:
  deny(lambda:authorize(p,{**event,k:bad},env,marker))
 for k,bad in [('commits',2),('head',{**event['pull_request']['head'],'ref':'old-branch'}),('base',{**event['pull_request']['base'],'sha':b})]:
  x=copy.deepcopy(event);x['pull_request'][k]=bad;deny(lambda:authorize(p,x,env,marker))
 x=json.loads(marker);x['scope']='old scope';deny(lambda:authorize(p,event,env,permit_bytes(x)))
 deny(lambda:authorize(p,event,env,marker+b' '))
 (p/'base').write_text('dirty');deny(lambda:authorize(p,event,env,marker))
l=lock();base=pathlib.Path(__file__).resolve().parent
for name,meta in l['runner_sources'].items():check(record(file(base,name,65536))==meta)
print(n,'synthetic Git admission and exact runner lock assertions passed')
