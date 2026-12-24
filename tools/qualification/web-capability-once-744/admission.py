"""Private draft admission. No provider actions, credentials or run creation."""
import json,os,re,subprocess
from pathlib import Path
ROOT_PATH="tools/qualification/web-capability-once-744"
PERMIT=ROOT_PATH+"/permit.json"
BRANCH="moon/web-capability-once-754-netlog-receipt"
REPO="yiyousiow000814/little-leaf"
REPO_ID=1403804463
SCOPE="one synthetic same-PCK ON/OFF capability, idle stock AudioWorklet readiness, at most one causal canvas activation per positive case, independent bounded redacted browser network receipt for exact local Worklet responses, existing ordinary Play only, no playback/sample/audio input"
HEX40=r"[0-9a-f]{40}"
NUM=r"[1-9][0-9]*"
def require(x,m):
 if not x:raise ValueError(m)
def fetch(repo,*args):
 return subprocess.check_output(["git","-C",str(repo),*args],timeout=10).decode().strip()
def header(repo,commit):
 text=fetch(repo,"cat-file","-p",commit).split("\n\n",1)[0].splitlines()
 return {"tree":next(x[5:] for x in text if x.startswith("tree ")),"parents":[x[7:] for x in text if x.startswith("parent ")]}
def permit_bytes(value):
 return (json.dumps(value,sort_keys=True,separators=(",",":"))+"\n").encode()
def authorize(repo,event,env,marker):
 # This guard does not prove global tamper-proof single consumption against a privileged
 # repo maintainer. The owner authorizes one fixed marker-only child and one opened PR.
 # All other normal events, retries and successor source trees refuse.
 require(env.get("GITHUB_ACTIONS")=="true" and env.get("RUNNER_ENVIRONMENT")=="github-hosted" and env.get("RUNNER_OS")=="Linux" and env.get("GITHUB_EVENT_NAME")=="pull_request" and env.get("GITHUB_RUN_ATTEMPT")=="1" and env.get("GITHUB_REPOSITORY")==REPO and env.get("PLAY_LOCKED_PROVISION")=="true" and env.get("GITHUB_HEAD_REF")==BRANCH,"wrong ordinary hosted context")
 require(event.get("action")=="opened" and event.get("repository",{}).get("id")==REPO_ID,"not initial in-repository PR open")
 p=event["pull_request"];base=p["base"];head=p["head"]
 require(head["repo"]["id"]==REPO_ID and base["repo"]["id"]==REPO_ID and head["ref"]==BRANCH and base["ref"]=="main" and p["commits"]==1,"wrong exact branch/ancestry slot")
 a=base["sha"];b=head["sha"];v=env["GITHUB_SHA"];run=env["GITHUB_RUN_ID"]
 require(all(re.fullmatch(HEX40,x) for x in [a,b,v]) and re.fullmatch(NUM,run),"invalid source/run identity")
 require(fetch(repo,"rev-parse","HEAD")==v,"checkout source differs")
 require(not fetch(repo,"status","--porcelain","--untracked-files=no"),"dirty tracked checkout")
 ah=header(repo,a);bh=header(repo,b);vh=header(repo,v)
 require(bh["parents"]==[a] and vh["parents"]==[a,b] and vh["tree"]==bh["tree"],"not an exact one-commit marker-only edge onto A")
 require(fetch(repo,"diff-tree","--no-commit-id","-r","--name-status",a,b)=="A\t"+PERMIT,"not marker-only")
 require(fetch(repo,"ls-tree",b,PERMIT).startswith("100644 blob "),"permit is not regular file")
 permit=json.loads(marker)
 expected={"schema":"LL-hosted-once-v1","scope":SCOPE,"base":a,"base_tree":ah["tree"],"branch":BRANCH,"lock_sha256":"f51aacc30c200dba522c77215e2044539ad7743ef8d4d5aed9910dc63d24df98","fixture_sha256":"48e13a7f24aea72d8d6c098a32302c7f8c72df3fffd09075de08937a0add80d4","max_runtime_s":180,"max_cases":5}
 require(marker==permit_bytes(expected) and permit==expected,"permit bytes or exact reviewed A identity changed")
 require(subprocess.check_output(["git","-C",str(repo),"show",f"{b}:{PERMIT}"],timeout=10)==marker,"tracked marker differs")
 return {"status":"admitted_once_scope","mode":"ordinary_play_marker_only","base":a,"base_tree":ah["tree"],"head":b,"source":v,"tree":vh["tree"],"run":run,"attempt":"1","pr":p["number"]}
