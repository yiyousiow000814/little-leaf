#!/usr/bin/env python3
"""Fail-closed equivalence proof using the exact .app immediately before and after GUI QA."""
import hashlib
import json
import plistlib
from pathlib import Path

from qa_macos_macho_receipt import exe_receipt
from qa_macos_pck_receipt import receipt

EXPECTED=json.loads("{\"packed\":{\"compiled_texture_count\":21,\"count\":472,\"engine\":[4,6,3],\"normalized_pck_sha256\":\"adfbbe051dfe694d7228fa4e56ef90a9ca3e66975d97e19f1a4d79a612382820\",\"paths_sha256\":\"ef4a954af118f4873193d26a0ac6bd27a7a7f2b8b58c3c21a9510cc90ec7a498\",\"raw_compiled_texture_sha256\":\"31e4d29de9eb478541c2ff68b0e1af200abac57b9605d21752ca3811b71578b2\"},\"unsigned_macho\":{\"arm64\":[\"d3bcd682f736cf3c56486fed66ae6af4f917686f7079aa54dc9b9bad12ed3d2d\",88563072,1130496],\"x86_64\":[\"5840534f3e793e4d78c4eb7a43bdd6098c52c43f23c8ed00dd3471df820fbea6\",94711072,1212416]},\"code_directory\":{\"arm64\":[{\"code_directory_only_resource_slot_masked\":\"6769f91ed069625b0138d914c3ebf84d627adf414845f5e1edea2bfcd250d7c8\",\"code_page_array_sha256\":\"66b0bc8856567a4a32f11d8a5297a965cf5e74fdd8c09a3f277cb1a14f9cc6c9\",\"code_pages\":21622,\"flags\":65538,\"hash_type\":2,\"version\":132352},{\"code_directory_only_resource_slot_masked\":\"4e9ded5ad3bdd649a3ac22f1e790ccc55c5c0bf4789d542b9c61559673c91438\",\"code_page_array_sha256\":\"8af4bb53be3ea113a299d62ac18c230faa807cb6fa83809b0d72acc6f481d7d3\",\"code_pages\":21622,\"flags\":65538,\"hash_type\":1,\"version\":132352}],\"x86_64\":[{\"code_directory_only_resource_slot_masked\":\"79591bb182719867a31896ede33ab2dc91a3c7327c6c32a7d564513e4a965f84\",\"code_page_array_sha256\":\"abd64963e6992a570260bcf645b8040fd7c004fa44f0c1fef05932845d1fe57a\",\"code_pages\":23123,\"flags\":65538,\"hash_type\":2,\"version\":132352},{\"code_directory_only_resource_slot_masked\":\"8bf4a34467faa4fa3588807582d1c277c508e8e719523ce7d62bcde92ca58c4d\",\"code_page_array_sha256\":\"df44d69bb0e3905526b25aa7c02f62d326a5ad7cd7cff851daf0dd6243381e57\",\"code_pages\":23123,\"flags\":65538,\"hash_type\":1,\"version\":132352}]},\"other_signature_slots\":{\"arm64\":[[2,4208856065,12,\"987920904eab650e75788c054aa0b0524e6a80bfc71aa32df8d237a61743f986\"],[5,4208882033,196,\"2a452e000a25dc8b3413f675dabe8e8a84bf29205604ad69d94afa48502683cd\"],[7,4208882034,10,\"f74c7fd1c7bfed48a7b84e6d636ce75f54a86b9e4c373d97a9c103f88cc2e913\"],[65536,4208855809,8,\"e6c83bc98a10348492c7d4d2378a54572ef29e1a5692ccd02b5e29f4b762d6a0\"]],\"x86_64\":[[2,4208856065,12,\"987920904eab650e75788c054aa0b0524e6a80bfc71aa32df8d237a61743f986\"],[5,4208882033,196,\"2a452e000a25dc8b3413f675dabe8e8a84bf29205604ad69d94afa48502683cd\"],[7,4208882034,10,\"f74c7fd1c7bfed48a7b84e6d636ce75f54a86b9e4c373d97a9c103f88cc2e913\"],[65536,4208855809,8,\"e6c83bc98a10348492c7d4d2378a54572ef29e1a5692ccd02b5e29f4b762d6a0\"]]},\"normalized_CodeResources\":\"d4c80a38eb104a6686ac8e1534caf5531937f31219436cc92b3657ae7e02cdf4\",\"bundle_paths\":{\"Contents/Resources/Little Leaf Cafe.pck\":\"1b3f042facf50b140cdb89651733395273b99518ed271e429e6a668de8b3e823\",\"Contents/_CodeSignature/CodeResources\":\"7818cbe548c919fbbd22f93e6874329db370a38882cfb01d056a2fad9f96bac5\",\"Contents/PkgInfo\":\"7e50a30efad50208a173203ced60818d693bb61266b75aa10927d1a2adce80cb\",\"Contents/Resources/PrivacyInfo.xcprivacy\":\"0535353bb08c25b8ce5ed9ac7e442a5994f402e0f6cbc4bed668cfc63c2ceac3\",\"Contents/Resources/icon.icns\":\"6deef557cf7ddacc04e0f2826697b135c6f5a6a2df7bdebece3f7c3fd053eba8\",\"Contents/Info.plist\":\"fefab561e8dcb732fee5fc7fba53680d8b3cecd59b29052cc19532fc5807bee6\",\"Contents/MacOS/Little Leaf Cafe\":\"c408c3242cf12133911733b4574db6872101599b1788676b539c43eaeaa6d63b\"},\"local_archive_role\":\"smoke-equivalent cross-export (not notarized)\"}")

def hash_raw(data): return hashlib.sha256(data).hexdigest()
def normalized_resources(resource_bytes, parts):
    d=plistlib.loads(resource_bytes)
    assert set(d)=={"files","files2","rules","rules2"}
    for key in ("files","files2"):
        assert set(d[key]) == set(parts)
        for name,(hash1,hash2) in parts.items():
            if key=="files":
                assert d[key][name]==bytes.fromhex(hash1)
                if name.endswith(".pck"): d[key][name]=bytes(20)
            else:
                assert d[key][name]=={"hash":bytes.fromhex(hash1),"hash2":bytes.fromhex(hash2)}
                if name.endswith(".pck"): d[key][name]={"hash":bytes(20),"hash2":bytes(32)}
    return hash_raw(plistlib.dumps(d,fmt=plistlib.FMT_BINARY,sort_keys=True))

def file_hash(path, alg):
    with path.open("rb") as f:
        return hashlib.file_digest(f,alg).hexdigest()

def raw_bundle_members(bundle):
    files={}
    for p in bundle.rglob("*"):
        assert not p.is_symlink(), "Unexpected Mac package symlink"
        if p.is_file():
            files[p.relative_to(bundle).as_posix()]=file_hash(p,"sha256")
    assert set(files)==set(EXPECTED["bundle_paths"]), "Mac package members changed"
    return files

def prove(bundle, exe, pck, commit, tree):
    raw=raw_bundle_members(bundle)
    for k,expected in EXPECTED["bundle_paths"].items():
        if not k.endswith((".pck","/CodeResources")) and "/MacOS/" not in k:
            assert raw[k]==expected,"Immutable app bundle member changed"
    rs=bundle/"Contents/_CodeSignature/CodeResources"
    plist=bundle/"Contents/Info.plist"
    info_payload=plist.read_bytes()
    res_payload=rs.read_bytes()
    resources={}
    for p in [pck, bundle/"Contents/Resources/PrivacyInfo.xcprivacy", bundle/"Contents/Resources/icon.icns"]:
        resources[p.relative_to(bundle/"Contents").as_posix()]=(file_hash(p,"sha1"),file_hash(p,"sha256"))
    res_norm=normalized_resources(res_payload,resources)
    assert res_norm==EXPECTED["normalized_CodeResources"], "CodeResources changed beyond the verified packed-data seal"
    binary=exe_receipt(exe.read_bytes(),res_payload,info_payload)
    assert {k:[v["code_before_signature_sha256"],v["code_length"],v["signature_length"]] for k,v in binary.items()}==EXPECTED["unsigned_macho"], "Actual machine code or signing extent changed"
    assert {k:v["validated_code_directories"] for k,v in binary.items()}==EXPECTED["code_directory"], "CodeDirectory changed beyond the verified CodeResources hash slot"
    assert {k:[s for s in v["slots"] if s[1]!=0xfade0c02] for k,v in binary.items()}==EXPECTED["other_signature_slots"], "Other signature slots changed"
    packed=receipt(pck)
    packed.pop("compiled_texture_path_hashes")
    assert packed==EXPECTED["packed"], "Packed resources / native imported textures differ"
    print("MAC_BOUND_PACKAGE_BEFORE_LAUNCH "+json.dumps(dict(source=commit,tree=tree,raw_bundle=raw,
        normalized_res_sha256=res_norm,packed=packed,code_sha256=EXPECTED["unsigned_macho"],
        gatekeeper_notarization="NOT_TESTED_NOT_NOTARIZED"),sort_keys=True,ensure_ascii=True),flush=True)
    return raw
