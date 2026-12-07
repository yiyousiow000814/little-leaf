#!/usr/bin/env python3
"""Build a single exact native Preview and emit hash receipts only; no runtime or delivery proof."""
import argparse
import json
import os
import tempfile
from pathlib import Path

import qa_macos_arm64 as qa
from qa_macos_macho_receipt import exe_receipt
from qa_macos_pck_receipt import receipt

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,required=True)
    a=p.parse_args()
    qa.require(qa.sys_platform(),"Requires standard hosted Apple Silicon VM")
    with tempfile.TemporaryDirectory(prefix="ll-mac-package-receipt-",dir=os.environ["RUNNER_TEMP"]) as d:
        work=Path(d)
        # Same exact native build as before; skip unrelated ordinary export and all app launches.
        preview=qa.prepare(a.source,work,roles=("preview",))["preview"]
        exe,raw,pck=qa.pair(preview,"preview")
        members={}
        for path in preview.rglob("*"):
            qa.require(not path.is_symlink(),"Unexpected app member symlink, not covered by receipt")
            if path.is_file():
                relative=path.relative_to(preview).as_posix()
                import hashlib
                key=hashlib.sha256(relative.encode("utf-8")).hexdigest()
                members[key]=qa.digest(path)
        value={"status":"NATIVE_MAC_PACKAGE_RECEIPT_ONLY","source":qa.SHA,"tree":qa.TREE,
               "raw_sha256":raw,"bundle_member_path_hashes":members,
               "macho":exe_receipt(exe.read_bytes()),"packed":receipt(pck)}
        print("MAC_NATIVE_PACKAGE_HASH_RECEIPT "+json.dumps(value,ensure_ascii=True,sort_keys=True),flush=True)

if __name__=="__main__": main()
