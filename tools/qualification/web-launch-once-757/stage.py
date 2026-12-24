"""Private launch-only registration. Does not invoke Chrome."""
import hashlib,json,os,re,stat,sys
from pathlib import Path
from admission import authorize,PERMIT,require,LOCK_SHA
HERE=Path(__file__).resolve().parent
SOURCES={"receipt.cjs","server.cjs","launch-isolation.cjs","netlog-file.cjs","runner.cjs"}
def sha(b):return hashlib.sha256(b).hexdigest()
def record(b):return {"bytes":len(b),"sha256":sha(b)}
def file(root,name,max_bytes):
 root=Path(root).absolute();p=root/name
 require(root.is_dir() and root.resolve()==root and p.resolve()==p,"unsafe path")
 st=p.lstat();require(stat.S_ISREG(st.st_mode) and 0<st.st_size<=max_bytes,"unsafe file")
 with p.open("rb") as f:b=f.read(max_bytes+1)
 require(len(b)==st.st_size,"changing input")
 return b
def lock():
 b=file(HERE,"lock.json",8192);require(sha(b)==LOCK_SHA,"wrong lock");return json.loads(b)
def prepare():
 env=os.environ;repo=Path(env["GITHUB_WORKSPACE"]).absolute();event=Path(env["GITHUB_EVENT_PATH"]).absolute()
 adm=authorize(repo,json.loads(file(event.parent,event.name,2<<20)),env,file(repo,PERMIT,4096))
 l=lock();require(set(l["runner_sources"])==SOURCES,"source list")
 rt=Path(env["RUNNER_TEMP"]).absolute();play_raw=file(rt,"web-build/evidence/fresh-tutorial-browser/fresh-tutorial-browser.json",2<<20)
 play=json.loads(play_raw);manifest_raw=file(rt,"web-build/web/release-manifest.json",2<<20);m=json.loads(manifest_raw)
 canary_raw=file(rt,"play-provision/browser-canary.json",4096);c=json.loads(canary_raw)
 require(c==l["chrome_canary"],"canary differs")
 require(play["status"]=="passed" and play["browser_verified"] is True and play["fresh_context"] is True and play["player_save_used"] is False and play["errors"]==[] and play["binding"]["source_commit"]==adm["source"] and play["binding"]["export_manifest_sha256"]==sha(manifest_raw),"ordinary play/source")
 require(m["source_commit"]==adm["source"] and m["workflow_run"]==adm["run"] and m["workflow_attempt"]=="1" and m["godot"]=="4.6.3.stable.official.7d41c59c4","ordinary manifest")
 src={name:file(HERE,name,65536) for name in SOURCES};require({n:record(b) for n,b in src.items()}==l["runner_sources"],"runner bytes changed")
 stage=rt/("ll-capability-once-"+adm["run"]);require(len(os.fsencode(stage/"t-XXXXXX"/".com.google.Chrome.XXXXXX"/"SingletonSocket"))<108,"socket path budget")
 stage.mkdir(mode=0o700)
 for name,b in src.items():(stage/name).write_bytes(b)
 binding={"schema":"LL-hosted-launch-binding-v1","admission":adm,"chromeCanary":c,"ordinaryPlaySha":sha(play_raw),"ordinaryManifestSha":sha(manifest_raw),"lockSha":LOCK_SHA}
 b=(json.dumps(binding,sort_keys=True,indent=2)+"\n").encode();(stage/"binding.json").write_bytes(b);print(sha(b))
if __name__=="__main__":
 if sys.argv[1:]!=["--stage-launch-approved-hosted"]:raise SystemExit("HOLD: explicit launch-only approval required")
 try:prepare()
 except Exception:raise SystemExit("HOLD: launch-only admission or runtime prerequisites unavailable")
