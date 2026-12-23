"""Offline exact-archive evidence tests; no browser, network, user data or publication."""
from contextlib import ExitStack
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch
import warnings
import zipfile

import yaml
from ci import install_tools
from ci import retain_threaded_template as tool


ROOT = Path(__file__).resolve().parents[2]


def archive(rows, mode=zipfile.ZIP_DEFLATED):
    out = io.BytesIO()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)  # deliberate duplicate-member controls
        with zipfile.ZipFile(out, "w", compression=mode) as z:
            for name, data in rows:
                z.writestr(name, data)
    return out.getvalue()


def sha(data):
    return hashlib.sha256(data).hexdigest()


class FixedToolchainAndRouteTests(unittest.TestCase):
    def test_exact_reviewed_pins_and_unmodified_normal_toolchain(self):
        self.assertEqual(tool.OUTER_BYTES, 1255918323)
        self.assertEqual((tool.THREADED_MEMBER, tool.THREADED_BYTES, tool.THREADED_SHA),
                         ("templates/web_release.zip", 9567847,
                          "1541239534dea19428f7c65bf94e89b2c95e45bdcde92989fd36f46ba85d3bcd"))
        self.assertEqual((tool.WASM_BYTES, tool.WASM_SHA),
                         (37024354, "e1196d01376a0bf8cff0fe96c9304c19ecdfd98269dae06c99f5d043914e4a07"))
        self.assertEqual(tool.NORMAL_SHA, "1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9")
        spec = install_tools.LOCK["templates"]
        self.assertEqual((spec["url"], spec["sha256"], spec["member"]),
                         (tool.OUTER_URL, tool.OUTER_SHA, tool.NORMAL_MEMBER))

    def test_only_ordinary_pr_build_and_successful_play_keep_bounded_evidence(self):
        jobs = yaml.safe_load((ROOT / ".github/workflows/build-web.yml").read_text())["jobs"]
        producer = jobs["build"]["steps"]
        install = next(s for s in producer if s.get("name") == "Install checksum-pinned Godot and official Web template")
        self.assertEqual(install["env"]["RETAIN_THREADED_TEMPLATE"],
                         "${{ needs.guard.outputs.parallel_ci == 'true' && github.event_name == 'pull_request' }}")
        self.assertEqual(install["run"].count("python3 tools/ci/install_tools.py godot"), 1)
        self.assertIn('if [[ "$RETAIN_THREADED_TEMPLATE" == true ]]', install["run"])
        full = next(s for s in producer if s.get("id") == "inputs")
        self.assertIn("${{ runner.temp }}/verified-threaded-template/", full["with"]["path"].splitlines())
        for s in producer:
            if s.get("id") != "inputs":
                self.assertNotIn("/verified-threaded-template/", s.get("with", {}).get("path", ""))
        play = jobs["play"]["steps"]
        retained = next(s for s in play if "tools.ci.retain_threaded_template" in s.get("run", ""))
        self.assertEqual(retained["if"], "env.PLAY_LOCKED_PROVISION == 'true' && github.event_name == 'pull_request'")
        self.assertEqual(retained["env"], {"RETAIN_THREADED_TEMPLATE":"true",
                                           "CI_INPUTS_ID":"${{ needs.build.outputs.inputs_id }}",
                                           "CI_INPUTS_DIGEST":"${{ needs.build.outputs.inputs_digest }}"})
        self.assertEqual(play[play.index(retained)-1]["name"], "Retain the verified public launcher in Play evidence")
        self.assertEqual(play[play.index(retained)+1]["name"], "Collect Play evidence without profiles")
        for name, job in jobs.items():
            if name not in {"build", "play"}:
                self.assertNotIn("--retain-threaded-web", str(job), name)
                self.assertNotIn("retain_threaded_template", str(job), name)
                self.assertNotIn("/verified-threaded-template/", str(job), name)


class ThreadedTemplateEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.env = {"RUNNER_TEMP": str(self.root), "GITHUB_EVENT_NAME": "pull_request",
                    "RETAIN_THREADED_TEMPLATE": "true", "GITHUB_SHA": "a" * 40,
                    "GITHUB_RUN_ID": "101", "GITHUB_RUN_ATTEMPT": "2",
                    "CI_INPUTS_ID": "204", "CI_INPUTS_DIGEST": "b" * 64}
        self.identity = tool.ordinary_identity(self.env)
        self.normal = b"ordinary-not-a-threaded-runtime"
        self.wasm = b"\x00asm\x01\x00\x00\x00"
        self.inner_rows = [("godot.wasm", self.wasm),
                           ("godot.js", b"test fixture only"),
                           ("godot.audio.worklet.js", b"audio"),
                           ("godot.audio.position.worklet.js", b"position")]
        self.raw = archive(self.inner_rows)
        self.rows = [(tool.NORMAL_MEMBER, self.normal), (tool.THREADED_MEMBER, self.raw),
                     ("templates/unrelated.bin", b"must not retain")]
        self.outer = archive(self.rows)
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        for key, v in {
            "THREADED_BYTES":len(self.raw), "THREADED_SHA":sha(self.raw),
            "WASM_BYTES":len(self.wasm), "WASM_SHA":sha(self.wasm),
            "OUTER_BYTES":len(self.outer), "OUTER_SHA":sha(self.outer),
            "NORMAL_SHA":sha(self.normal),
        }.items():
            self.stack.enter_context(patch.object(tool,key,v))
        self.folder = self.root / "godot-tools"
        self.folder.mkdir()

    def capture(self, outer=None, checksum=None, size=None, normal=None):
        with zipfile.ZipFile(io.BytesIO(self.outer if outer is None else outer)) as z:
            tool.capture(z, tool.OUTER_SHA if checksum is None else checksum,
                         tool.OUTER_BYTES if size is None else size,
                         tool.NORMAL_SHA if normal is None else normal,
                         self.root, self.identity)

    def manifest(self):
        return self.identity | {"godot":tool.VERSION, "tag":"",
                                "packed_smoke":"passed",
                                "toolchain_verification":"checksum-pinned-official-archives",
                                "web_template_sha256":tool.NORMAL_SHA,
                                "toolchain_receipt":{"templates":{"url":tool.OUTER_URL,
                                   "archive_sha256":tool.OUTER_SHA,"member":tool.NORMAL_MEMBER,
                                   "member_sha256":tool.NORMAL_SHA}}}

    def flush_manifest(self, data=None):
        path=self.root/"web-build/web/release-manifest.json"
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(self.manifest() if data is None else data))
        return path

    def no_build_published(self):
        self.assertFalse(os.path.lexists(self.root/tool.INPUT_DIR))
        self.assertFalse(list(self.root.glob(".threaded-template-*")))

    def no_play_published(self):
        self.assertFalse(os.path.lexists(self.root/"browser-evidence"/tool.PLAY_DIR))
        self.assertFalse(list(self.root.glob(".threaded-template-*")))

    def test_actual_normal_and_variant_installer_share_one_download_and_delete_outer(self):
        spec={"url":"fixture-only","sha256":sha(self.outer),"member":tool.NORMAL_MEMBER}
        dest=self.folder/"web_nothreads_release.zip"
        with patch.dict(install_tools.LOCK, {"templates":spec}), \
             patch.object(install_tools.urllib.request, "urlopen", return_value=io.BytesIO(self.outer)) as read:
            original=install_tools.install("templates",dest)
        read.assert_called_once_with("fixture-only",timeout=120)
        self.assertEqual(dest.read_bytes(), self.normal)
        self.assertFalse((self.root/"templates.zip").exists())
        self.no_build_published()
        ctx=tool.capture_context(self.folder,self.env)
        with patch.dict(install_tools.LOCK, {"templates":spec}), \
             patch.object(install_tools.urllib.request, "urlopen", return_value=io.BytesIO(self.outer)) as read:
            retained=install_tools.install("templates",dest,retained_threaded=ctx)
        read.assert_called_once_with("fixture-only",timeout=120)
        self.assertEqual(retained,original)
        self.assertEqual(dest.read_bytes(),self.normal)
        self.assertFalse((self.root/"templates.zip").exists())
        out=self.root/tool.INPUT_DIR
        self.assertEqual({p.name for p in out.iterdir()},{tool.ZIP_NAME,tool.RECEIPT_NAME})
        self.assertEqual((out/tool.ZIP_NAME).read_bytes(),self.raw)
        self.assertEqual(json.loads((out/tool.RECEIPT_NAME).read_text()),tool.expected_receipt(self.identity,tool.verify_template(self.raw)))
        self.assertFalse((self.folder/"web_release.zip").exists())
        self.assertFalse(list(self.root.glob(".threaded-template-*")))

    def test_cli_keeps_identical_normal_env_and_toolchain_receipt(self):
        # Both versions use the original installer and real local ZIP parser.
        # The download function is a local byte stream; no HTTP is contacted.
        member=install_tools.LOCK["godot"]["member"]
        binary=archive([(member,b"never executed synthetic tool")])
        specs={"godot":{"url":"fixture-godot","sha256":sha(binary),"member":member},
               "templates":{"url":"fixture-template","sha256":sha(self.outer),"member":tool.NORMAL_MEMBER}}
        payloads={"fixture-godot":binary,"fixture-template":self.outer}
        receipts=[]
        for label,flag in (("original",False),("retaining",True)):
            directory=self.root/label;directory.mkdir()
            output=directory/"godot-tools"
            env=self.env|{"RUNNER_TEMP":str(directory),"GITHUB_ENV":str(directory/"env"),
                          "GITHUB_PATH":str(directory/"path"),"RETAIN_THREADED_TEMPLATE":"true" if flag else "false"}
            argv=["install_tools.py","godot","--output",str(output)]
            if flag:argv.append("--retain-threaded-web")
            with patch.dict(install_tools.LOCK,specs),patch.dict(os.environ,env,clear=True), \
                 patch("sys.argv",argv),patch.object(install_tools.urllib.request,"urlopen",side_effect=lambda url,timeout:io.BytesIO(payloads[url])) as read:
                install_tools.main()
            self.assertEqual([c.args[0] for c in read.call_args_list],["fixture-godot","fixture-template"])
            self.assertEqual((directory/"env").read_text().splitlines(),[
                f"GODOT_TEMPLATE={output/'web_nothreads_release.zip'}",
                f"GODOT_TOOLCHAIN_RECEIPT={output/'godot-toolchain-receipt.json'}"])
            self.assertEqual((directory/"path").read_text().strip(),str(output))
            self.assertEqual((output/"web_nothreads_release.zip").read_bytes(),self.normal)
            self.assertEqual({p.name for p in output.iterdir()},
                             {"godot","web_nothreads_release.zip","godot-toolchain-receipt.json"})
            receipts.append((output/"godot-toolchain-receipt.json").read_bytes())
            self.assertEqual((directory/tool.INPUT_DIR).exists(),flag)
            self.assertFalse((directory/"templates.zip").exists())
            self.assertFalse((directory/"godot.zip").exists())
        self.assertEqual(receipts[0],receipts[1])

    def test_flag_is_only_normal_ordinary_pull_request_before_network(self):
        self.assertEqual(tool.capture_context(self.folder,self.env),(self.root,self.identity))
        for field,value in (("GITHUB_EVENT_NAME","push"),("GITHUB_EVENT_NAME","workflow_dispatch"),
                            ("RETAIN_THREADED_TEMPLATE","false"),("GITHUB_SHA","HEAD"),
                            ("GITHUB_RUN_ID","0"),("GITHUB_RUN_ATTEMPT","")):
            with self.subTest(field=field),self.assertRaises(ValueError):
                tool.capture_context(self.folder,self.env|{field:value})
        for folder in (self.root/"different",Path("godot-tools")):
            with self.assertRaises(ValueError):tool.capture_context(folder,self.env)
        other=self.root/"other";other.mkdir()
        alias=self.root/"alias";alias.symlink_to(other,target_is_directory=True)
        with self.assertRaises(ValueError):tool.capture_context(alias/"godot-tools",self.env|{"RUNNER_TEMP":str(alias)})
        with patch.object(install_tools.urllib.request,"urlopen") as read:
            for args in [["godot","--native-only"],["butler"],["chrome"]]:
                with patch("sys.argv",["install_tools.py",*args,"--output",str(self.folder),"--retain-threaded-web"]),self.assertRaises(SystemExit):
                    install_tools.main()
            with self.assertRaises(ValueError):
                install_tools.install("chrome",self.folder/"chrome",retained_threaded=(self.root,self.identity))
            read.assert_not_called()
        self.no_build_published()

    def test_capture_invalid_preimage_and_normal_pin(self):
        for kw in ({"checksum":"0"*64},{"size":1},{"normal":"0"*64}):
            with self.subTest(kw=kw),self.assertRaises(ValueError):self.capture(**kw)
            self.no_build_published()

    def test_missing_duplicate_wrong_size_wrong_bytes_and_links_are_refused(self):
        link=zipfile.ZipInfo(tool.THREADED_MEMBER);link.create_system=3;link.external_attr=(stat.S_IFLNK|0o777)<<16
        wrong=b"x"+self.raw[1:]
        variants=[[(tool.NORMAL_MEMBER,self.normal)],
                  self.rows+[(tool.THREADED_MEMBER,self.raw)],
                  [(tool.THREADED_MEMBER,self.raw+b"x")],
                  [(tool.THREADED_MEMBER,wrong)],
                  [(link,self.raw)]]
        for i,rows in enumerate(variants):
            with self.subTest(i=i),self.assertRaises((ValueError,zipfile.BadZipFile)):
                self.capture(archive(rows))
            self.no_build_published()
        with self.assertRaises(ValueError):self.capture(archive(self.rows,zipfile.ZIP_BZIP2))
        self.no_build_published()

    def test_inner_wasm_and_companions_checked_not_executed(self):
        invalid=[[(k,(b"tampered"[:len(v)] if k=="godot.wasm" else v)) for k,v in self.inner_rows],
                 self.inner_rows[:-1],self.inner_rows+[("godot.wasm",self.wasm)]]
        for rows in invalid:
            raw=archive(rows)
            with patch.object(tool,"THREADED_BYTES",len(raw)),patch.object(tool,"THREADED_SHA",sha(raw)):
                with self.assertRaises(ValueError):tool.verify_template(raw)
        self.assertEqual(tool.verify_template(self.raw),{"name":"godot.wasm","bytes":len(self.wasm),"sha256":sha(self.wasm)})

    def test_capture_never_overwrites_or_publishes_partial_failure(self):
        path=self.root/tool.INPUT_DIR;path.mkdir();sentinel=path/"sentinel";sentinel.write_text("untouched")
        with self.assertRaises(ValueError):self.capture()
        self.assertEqual(list(path.iterdir()),[sentinel])
        self.assertEqual(sentinel.read_text(),"untouched")
        sentinel.unlink();path.rmdir()
        with patch.object(tool.os,"rename",side_effect=OSError("fixture rename failure")),self.assertRaises(OSError):self.capture()
        self.no_build_published()

    def test_play_retains_two_allowed_files_with_exact_producer_binding(self):
        self.capture();manifest=self.flush_manifest()
        evidence=self.root/"browser-evidence";evidence.mkdir()
        (evidence/"existing.txt").write_text("existing ordinary evidence")
        (self.root/"private-not-input").write_text("not retained")
        tool.retain_for_play(self.root,self.env)
        out=evidence/tool.PLAY_DIR
        self.assertEqual({p.name for p in out.iterdir()},{tool.ZIP_NAME,tool.RECEIPT_NAME})
        self.assertEqual((out/tool.ZIP_NAME).read_bytes(),self.raw)
        receipt=json.loads((out/tool.RECEIPT_NAME).read_text())
        self.assertEqual(receipt["producer"],tool.expected_receipt(self.identity,tool.verify_template(self.raw)))
        self.assertEqual(receipt["ci_inputs_artifact_id"],"204")
        self.assertEqual(receipt["ci_inputs_artifact_digest"],"b"*64)
        self.assertEqual(receipt["normal_release_manifest_sha256"],sha(manifest.read_bytes()))
        self.assertEqual((evidence/"existing.txt").read_text(),"existing ordinary evidence")
        with self.assertRaises(ValueError):tool.retain_for_play(self.root,self.env)
        self.assertFalse(list(self.root.glob(".threaded-template-*")))

    def test_play_wrong_run_attempt_digest_or_nonordinary_route_fail_closed(self):
        self.capture();self.flush_manifest()
        for k,v in (("GITHUB_SHA","c"*40),("GITHUB_RUN_ID","102"),("GITHUB_RUN_ATTEMPT","1"),
                    ("CI_INPUTS_ID","x"),("CI_INPUTS_DIGEST","bad"),
                    ("GITHUB_EVENT_NAME","workflow_dispatch"),("RETAIN_THREADED_TEMPLATE","false")):
            with self.subTest(k=k),self.assertRaises(ValueError):tool.retain_for_play(self.root,self.env|{k:v})
            self.no_play_published()
        with self.assertRaises(ValueError):tool.retain_for_play(self.root,self.env|{"RUNNER_TEMP":"/"})
        self.no_play_published()

    def test_play_requires_exact_normal_manifest_and_receipt(self):
        self.capture()
        for k,v in (("tag","v0.1.11"),("source_commit","c"*40),("workflow_attempt","1"),
                    ("godot","other"),("packed_smoke","failed"),
                    ("toolchain_verification","other"),("web_template_sha256","f"*64),
                    ("toolchain_receipt",{})):
            self.flush_manifest(self.manifest()|{k:v})
            with self.subTest(k=k),self.assertRaises(ValueError):tool.retain_for_play(self.root,self.env)
            self.no_play_published()
        self.flush_manifest()
        path=self.root/tool.INPUT_DIR/tool.RECEIPT_NAME
        data=json.loads(path.read_bytes());data["extra"]="must reject unknown evidence"
        path.write_text(json.dumps(data))
        with self.assertRaises(ValueError):tool.retain_for_play(self.root,self.env)
        self.no_play_published()

    def test_play_rejects_wrong_payload_extra_content_and_symlinks(self):
        self.capture();self.flush_manifest()
        src=self.root/tool.INPUT_DIR
        path=src/tool.ZIP_NAME
        for raw in (b"",b"x"*tool.THREADED_BYTES,self.raw+b"x"):
            path.write_bytes(raw)
            with self.assertRaises(ValueError):tool.retain_for_play(self.root,self.env)
            self.no_play_published()
        path.write_bytes(self.raw)
        extra=src/"profile";extra.write_text("unexpected data")
        with self.assertRaises(ValueError):tool.retain_for_play(self.root,self.env)
        extra.unlink()
        target=self.root/"other.zip";target.write_bytes(self.raw)
        path.unlink();path.symlink_to(target)
        with self.assertRaises(ValueError):tool.retain_for_play(self.root,self.env)
        self.no_play_published()
        path.unlink();path.write_bytes(self.raw)
        manifest=self.root/"web-build/web/release-manifest.json"
        other=self.root/"other-manifest";manifest.rename(other);manifest.symlink_to(other)
        with self.assertRaises(ValueError):tool.retain_for_play(self.root,self.env)
        self.no_play_published()
        manifest.unlink();other.rename(manifest)
        destination=self.root/"browser-evidence"
        if destination.exists():destination.rmdir()
        otherdir=self.root/"untouched";otherdir.mkdir()
        destination.symlink_to(otherdir,target_is_directory=True)
        with self.assertRaises(ValueError):tool.retain_for_play(self.root,self.env)
        self.assertEqual(list(otherdir.iterdir()),[])


if __name__ == "__main__":
    unittest.main()
