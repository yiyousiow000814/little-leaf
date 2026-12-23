"""Move only the pinned normal export launcher's privately received main PCK into MEMFS.

Do not patch the Godot template, Wasm, pack, public preloadFile/copyToFS semantics,
or the separate CrazyGames build. No custom HTTP cache or Thread Support.
"""
import hashlib
from pathlib import Path

INPUT = "cabf68a1a67bf83f1aec4570fe0bd31d3f416efa6a79f02bba192adc409cda26"
V1_OUTPUT = "5abe120f7bbdf6f3090fe8b29b9e95ea8e5015bd0630c3d69785b342bc603d40"
V2_OUTER_OUTPUT = "2c2f249e48a0485d5a6a3b6a2c9cc6f1a09f7faabca4fad016d1de68d7e6d962"
OUTPUT = "f336c31dc3ac0e61737d599d65aaf9e764a1bc94165c864b152f36487bbe7444"
PATCH_ID = "godot-web-owned-boot-pack-v2-error-forward-complete"

# Mark complete, same-name, length-checked 200 responses from the private startGame
# call only. Consume the flag once; explicit buffers, retries that fail, redirects
# and partial downloads retain ordinary semantics. No cache across starts.
REPLACEMENTS = (
    (b'function loadFetch(file, tracker, fileSize, raw) {',
     b'function loadFetch(file, tracker, fileSize, raw, ownComplete) {'),
    (b'return tr.arrayBuffer();',
     b'const complete = tr.arrayBuffer();\n\t\t\tif (!ownComplete || response.status !== 200 || response.redirected) return complete;\n\t\t\treturn complete.then((buffer) => {\n\t\t\t\tif (fileSize > 0 && fileSize === buffer.byteLength) ownComplete.add(buffer);\n\t\t\t\treturn buffer;\n\t\t\t});'),
    (b'this.loadPromise = function (file, fileSize, raw = false) {',
     b'this.loadPromise = function (file, fileSize, raw = false, ownComplete = null) {'),
    (b'file, loadingFiles, fileSize, raw), DOWNLOAD',
     b'file, loadingFiles, fileSize, raw, ownComplete), DOWNLOAD'),
    (b'this.preload = function (pathOrBuffer, destPath, fileSize) {',
     b'this.preload = function (pathOrBuffer, destPath, fileSize, ownComplete = null) {'),
    (b'this.loadPromise(pathOrBuffer, fileSize).then',
     b'this.loadPromise(pathOrBuffer, fileSize, false, ownComplete).then'),
    (b'const preloader = new Preloader();',
     b'const preloader = new Preloader();\n\tconst mainPackToken = Symbol();\n\tconst ownedBootBytes = new WeakSet();'),
    (b'preloadFile: function (file, path) {',
     b'preloadFile: function (file, path, origin) {'),
    (b'return preloader.preload(file, path, this.config.fileSizes[file]);',
     b'return preloader.preload(file, path, this.config.fileSizes[file], origin === mainPackToken && file === "index.pck" && path === file ? ownedBootBytes : null);'),
    (b'this.preloadFile(pack, pack),',
     b'this.preloadFile(pack, pack, exe === "index" ? mainPackToken : null),'),
    (b"me.rtenv['copyToFS'](file.path, file.buffer);",
     b"me.rtenv['copyToFS'](file.path, file.buffer, ownedBootBytes.delete(file.buffer));"),
    (b'copy_to_fs:function(path,buffer){',
     b'main_pack_transfer_ok:null,copy_to_fs:function(path,buffer,fromBootFetcher){'),
    (b'FS.writeFile(path,new Uint8Array(buffer))}};var GodotOS=',
     # Test real detachment on disposable bytes. Older hosts and refused transfers copy.
     b'if(fromBootFetcher===true&&path==="index.pck"&&buffer instanceof ArrayBuffer&&buffer.byteLength>0){'
     b'if(GodotFS.main_pack_transfer_ok===null){GodotFS.main_pack_transfer_ok=false;try{'
     b'if(typeof ArrayBuffer.prototype.transfer==="function"){const probe=new Uint8Array([31,47]);'
     b'const moved=ArrayBuffer.prototype.transfer.call(probe.buffer);'
     b'GodotFS.main_pack_transfer_ok=probe.byteLength===0&&moved.byteLength===2&&new Uint8Array(moved)[1]===47}'
     b'}catch{}}if(GodotFS.main_pack_transfer_ok){const length=buffer.byteLength;let owned;try{'
     b'owned=ArrayBuffer.prototype.transfer.call(buffer)}catch{}'
     b'if(owned instanceof ArrayBuffer&&owned.byteLength===length&&buffer.byteLength===0){'
     b'FS.writeFile(path,new Uint8Array(owned),{canOwn:true});return}'
     b'if(buffer.byteLength!==length)throw Error("Main package transfer did not preserve its data")}'
     b'}FS.writeFile(path,new Uint8Array(buffer))}};var GodotOS='),
)
# Reviewed successor of the original exact v1 launcher.
SUCCESSOR_REPLACEMENTS = (
    (b'onloadprogress(reader, controller).then(function () {\n\t\t\t\t\tcontroller.close();\n\t\t\t\t});',
     b'onloadprogress(reader, controller).then(function () {\n\t\t\t\t\tcontroller.close();\n\t\t\t\t}, function (error) {\n\t\t\t\t\tcontroller.error(error);\n\t\t\t\t});'),
    (b'\t\t\t\t\t\tpromise.then(function (response) {',
     b'\t\t\t\t\t\t// Some supported toolchains use thenables. Keep the existing success\n\t\t\t\t\t\t// sequence and forward both rejected inputs and synchronous callback errors.\n\t\t\t\t\t\tfunction forward(step) {\n\t\t\t\t\t\t\treturn function (value) {\n\t\t\t\t\t\t\t\ttry { step(value); } catch (error) { reject(error); }\n\t\t\t\t\t\t\t};\n\t\t\t\t\t\t}\n\t\t\t\t\t\tpromise.then(forward(function (response) {'),
    (b'Godot(me.config.getModuleConfig(loadPath, cloned)).then(function (module) {',
     b'Godot(me.config.getModuleConfig(loadPath, cloned)).then(forward(function (module) {'),
    (b"module['initFS'](paths).then(function (err) {",
     b"module['initFS'](paths).then(forward(function (err) {"),
    (b'\t\t\t\t\t\t\t\t\tresolve();\n\t\t\t\t\t\t\t\t});\n\t\t\t\t\t\t\t});\n\t\t\t\t\t\t});',
     b'\t\t\t\t\t\t\t\t\tresolve();\n\t\t\t\t\t\t\t\t}), reject);\n\t\t\t\t\t\t\t}), reject);\n\t\t\t\t\t\t}), reject);'),
)

# Godot's asynchronous instantiateWasm callback returns its chain, and the
# exact generated Emscripten wrapper forwards failure without changing callback
# success or legacy callback-only custom instantiators.
CALLBACK_REPLACEMENTS = (
    (b'Module["instantiateWasm"](info,(inst,mod)=>{resolve(receiveInstance(inst,mod))})',
     b'const pending=Module["instantiateWasm"](info,(inst,mod)=>{resolve(receiveInstance(inst,mod))});if(pending&&typeof pending.then==="function"){pending.then(undefined,reject)}'),
    (b"\t\t\t\tif (typeof (WebAssembly.instantiateStreaming) !== 'undefined') {\n\t\t\t\t\tWebAssembly.instantiateStreaming(Promise.resolve(r), imports).then(done);\n\t\t\t\t} else {\n\t\t\t\t\tr.arrayBuffer().then(function (buffer) {\n\t\t\t\t\t\tWebAssembly.instantiate(buffer, imports).then(done);\n\t\t\t\t\t});\n\t\t\t\t}\n\t\t\t\tr = null;\n\t\t\t\treturn {};",
     b"\t\t\t\tlet pending;\n\t\t\t\tif (typeof (WebAssembly.instantiateStreaming) !== 'undefined') {\n\t\t\t\t\tpending = WebAssembly.instantiateStreaming(Promise.resolve(r), imports).then(done);\n\t\t\t\t} else {\n\t\t\t\t\tpending = r.arrayBuffer().then(function (buffer) {\n\t\t\t\t\t\treturn WebAssembly.instantiate(buffer, imports);\n\t\t\t\t\t}).then(done);\n\t\t\t\t}\n\t\t\t\tr = null;\n\t\t\t\treturn pending;"),
)

def adopt_web_boot_pack(runtime: Path) -> dict:
    # Fail the build on an unfamiliar generator. Stock fallback is a *runtime*
    # compatibility choice on a known export, never a false successful build.
    before = runtime.read_bytes()
    if hashlib.sha256(before).hexdigest() != INPUT:
        raise ValueError("Unexpected post-WebGL runtime; the boot-package transform needs review")
    result = before
    for old, new in REPLACEMENTS:
        if result.count(old) != 1:
            raise ValueError("Ambiguous boot-package transform anchor")
        result = result.replace(old, new, 1)
    if hashlib.sha256(result).hexdigest() != V1_OUTPUT:
        raise ValueError("Unexpected boot-package v1 transform postimage")
    for old, new in SUCCESSOR_REPLACEMENTS:
        if result.count(old) != 1:
            raise ValueError("Ambiguous boot-package successor anchor")
        result = result.replace(old, new, 1)
    if hashlib.sha256(result).hexdigest() != V2_OUTER_OUTPUT:
        raise ValueError("Unexpected boot-package outer error postimage")
    for old, new in CALLBACK_REPLACEMENTS:
        if result.count(old) != 1:
            raise ValueError("Ambiguous WebAssembly callback anchor")
        result = result.replace(old, new, 1)
    if hashlib.sha256(result).hexdigest() != OUTPUT:
        raise ValueError("Unexpected boot-package successor postimage")
    runtime.write_bytes(result)
    return {"id": PATCH_ID, "file": runtime.name, "input_sha256": INPUT, "output_sha256": OUTPUT}
