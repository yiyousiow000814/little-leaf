"""Stage only after the exact future approved marker. Never launches browser."""
import argparse,gzip,hashlib,io,json,os,re,shutil,stat,sys,zipfile
from pathlib import Path
from admission import authorize,PERMIT,require
import retain_template
HERE=Path(__file__).resolve().parent
LOCK_SHA="f51aacc30c200dba522c77215e2044539ad7743ef8d4d5aed9910dc63d24df98"
def sha(b):return hashlib.sha256(b).hexdigest()
def record(b):return {"bytes":len(b),"sha256":sha(b)}
def checked_json(raw):
 def hook(pairs):
  out={}
  for k,v in pairs:
   require(k not in out,"duplicate JSON key");out[k]=v
  return out
 return json.loads(raw,object_pairs_hook=hook,parse_constant=lambda x:require(False,"invalid JSON"))
def file(root,rel,cap):
 root=Path(root).absolute();p=root/rel
 require(root.is_dir() and root.resolve()==root and p.resolve()==p,"unsafe root/member path")
 st=p.lstat()
 require(stat.S_ISREG(st.st_mode) and 0<st.st_size<=cap,"unsafe size/type")
 with p.open("rb") as f:b=f.read(cap+1)
 require(len(b)==st.st_size,"changing member")
 return b
def lock():
 b=file(HERE,"lock.json",16384);require(sha(b)==LOCK_SHA,"changed reviewed lock")
 return checked_json(b)
def fixture(l):
 b=file(HERE,"fixture.pck.gz",2<<20);require(record(b)==l["compressed_fixture"],"compressed fixture identity")
 with gzip.GzipFile(fileobj=io.BytesIO(b),mode="rb") as g:pck=g.read(l["files"]["index.pck"]["bytes"]+1)
 require(record(pck)==l["files"]["index.pck"],"exact fixture identity")
 return pck
def verify(l,manifest_raw,handoff_raw,play_raw,canary_raw,on_raw,identity_raw,normal_blobs,pck,source,run,attempt,ci_id,ci_digest):
 require(re.fullmatch(r"[1-9][0-9]*",ci_id) and re.fullmatch(r"[0-9a-f]{64}",ci_digest),"missing CI artifact binding")
 m=checked_json(manifest_raw);h=checked_json(handoff_raw);p=checked_json(play_raw);c=checked_json(canary_raw);identity=checked_json(identity_raw)
 require(m.get("source_commit")==source and m.get("workflow_run")==run and m.get("workflow_attempt")==attempt=="1" and m.get("godot")=="4.6.3.stable.official.7d41c59c4" and m.get("tag")=="" and m.get("packed_smoke")=="passed" and m.get("toolchain_verification")=="checksum-pinned-official-archives" and m.get("web_template_sha256")==retain_template.NORMAL_SHA,"unqualified same-run normal export")
 require(h.get("status")=="passed" and h.get("successor_checks")==53 and h.get("export_js_sha256")==l["files"]["index.js"]["sha256"],"unexpected V3 handoff result")
 require(p.get("browser_verified") is True and p.get("player_save_used") is False and p.get("fresh_context") is True and p["binding"]["source_commit"]==source and p["binding"]["export_manifest_sha256"]==sha(manifest_raw),"ordinary real Play source/manifest mismatch")
 require(c==l["chrome_canary"],"Chrome canary differs")
 require(record(on_raw)==l["official_threaded_zip"],"raw ON official zip changed")
 wasm=retain_template.verify_template(on_raw)
 expected={"schema":"little-leaf.ordinary-play-threaded-template.v1","producer":retain_template.expected_receipt({"source_commit":source,"workflow_run":run,"workflow_attempt":attempt,"event":"pull_request"},wasm),"ci_inputs_artifact_id":ci_id,"ci_inputs_artifact_digest":ci_digest,"normal_release_manifest_sha256":sha(manifest_raw)}
 require(identity==expected,"ordinary sibling template receipt mismatch")
 require(m.get("toolchain_receipt",{}).get("templates")=={"url":retain_template.OUTER_URL,"archive_sha256":retain_template.OUTER_SHA,"member":retain_template.NORMAL_MEMBER,"member_sha256":retain_template.NORMAL_SHA},"ordinary toolchain receipt changed")
 require(set(normal_blobs)=={"index.js","index.wasm","index.audio.worklet.js","index.audio.position.worklet.js"},"wrong normal member set")
 for name,b in normal_blobs.items():require(record(b)==m["files"][name]==l["files"][name],"normal runtime changed")
 blobs=dict(normal_blobs);blobs["index.pck"]=pck
 with zipfile.ZipFile(io.BytesIO(on_raw)) as z:
  for name in ["godot.js","godot.wasm","godot.audio.worklet.js","godot.audio.position.worklet.js"]:
   b=z.read(name);dest="threaded-index"+name[5:]
   require(record(b)==l["files"][dest],"ON binary member changed");blobs[dest]=b
 require({n:record(b) for n,b in blobs.items()}==l["files"],"inconsistent exact binary set")
 return blobs,{"source_commit":source,"workflow_run":run,"workflow_attempt":attempt,"manifest_sha256":sha(manifest_raw),"successor_checks":53},identity,c
def prepare():
 env=os.environ
 repo=Path(env["GITHUB_WORKSPACE"]).absolute()
 permit=repo/PERMIT
 event_path=Path(env["GITHUB_EVENT_PATH"]).absolute()
 adm=authorize(repo,checked_json(file(event_path.parent,event_path.name,2<<20)),env,file(repo,PERMIT,4096))
 l=lock();pck=fixture(l)
 rt=Path(env["RUNNER_TEMP"]).absolute()
 normal={name:file(rt,"web-build/web/"+name,meta["bytes"]) for name,meta in l["files"].items() if name.startswith("index.") and name!="index.pck"}
 blobs,normal_receipt,threaded_receipt,c=verify(l,file(rt,"web-build/web/release-manifest.json",2<<20),file(rt,"web-build/evidence/pack-handoff-protocol.json",16384),file(rt,"web-build/evidence/fresh-tutorial-browser/fresh-tutorial-browser.json",2<<20),file(rt,"play-provision/browser-canary.json",4096),file(rt,"browser-evidence/official-threaded-template/web_release.zip",9567847),file(rt,"browser-evidence/official-threaded-template/identity.json",16384),normal,pck,adm["source"],adm["run"],adm["attempt"],env["CI_INPUTS_ID"],env["CI_INPUTS_DIGEST"])
 # Fresh one-run directory. Never the game/artifact content or game PCK.
 stage=rt/("ll-capability-once-"+adm["run"]);stage.mkdir(mode=0o700)
 bdir=stage/"verified";bdir.mkdir(mode=0o700)
 for name,b in blobs.items():(bdir/name).write_bytes(b)
 expected_sources=set(["contract.js","probe.js","probe.css","server.cjs","run_hosted.cjs","receipt.cjs","gate.cjs","ledger.cjs","netlog-file.cjs"])
 require(set(l["runner_sources"])==expected_sources,"wrong exact runner source set")
 for name in sorted(expected_sources):
  b=file(HERE,name,65536)
  require(record(b)==l["runner_sources"][name],"changed reviewed runner source")
  (stage/name).write_bytes(b)
 manifest={"schema":"LL-hosted-capability-bundle-v1","admission":adm,"normal_qualification":normal_receipt,"threaded_qualification":threaded_receipt,"chrome_canary":c,"files":{name:record(b) for name,b in blobs.items()}}
 b=(json.dumps(manifest,indent=2)+"\n").encode()
 (bdir/"bundle.json").write_bytes(b)
 # A fixed digest only; no untrusted shell interpolation or paths.
 print(sha(b))
if __name__=="__main__":
 if sys.argv[1:]!=["--stage-approved-hosted"]:raise SystemExit("HOLD: explicit separately authorized hosted staging only")
 try:prepare()
 except Exception:raise SystemExit("HOLD: approved marker/runtime prerequisites unavailable")
