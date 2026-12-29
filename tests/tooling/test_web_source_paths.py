"""Offline path parity and source binding checks for the Web gates. No browser or GPU."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/build"))
from project_layout import PRODUCTION_FILES, resource_name, source_path


def git(*args):
    return subprocess.check_output(["git", "-c", "gc.auto=0", *args], cwd=ROOT)


def file(label):
    path = ROOT / label
    return path.read_bytes() if path.is_file() else git("show", "HEAD:" + label)


class BrowserSources(unittest.TestCase):
    def test_exporter_and_browser_agree(self):
        tree = ast.parse(file("tools/build/build_web.py"))
        dirs, = (ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                 and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "PRODUCTION_DIRS")
        labels = {}
        for path in git("ls-files", "-z").decode().split("\0"):
            name = resource_name(path)
            if name and (name in PRODUCTION_FILES or name.split("/")[0] in dirs):
                labels[name] = source_path(ROOT, name).relative_to(ROOT).as_posix()
        quality = sorted(name for name in PRODUCTION_FILES if name.startswith("quality/"))
        self.assertTrue({"quality/quality.gd", "quality/menu.gd",
                         "quality/page.gd", "quality/levels.json"}.issubset(quality))
        with tempfile.TemporaryDirectory() as folder:
            test = Path(folder)
            for script in ("tests/tooling/source_paths.js", "tests/rendering/wall_compatibility_helpers.js"):
                (test / script).parent.mkdir(parents=True, exist_ok=True)
                (test / script).write_bytes(file(script))
            (test / "game/quality").mkdir(parents=True)
            (test / "game/project.godot").touch()
            (test / "historical").mkdir()
            hashes = {}
            for name in quality:
                data = file(labels[name])
                (test / labels[name]).write_bytes(data)
                hashes[name] = hashlib.sha256(data).hexdigest()
            (test / "expected.json").write_text(json.dumps({
                "files": sorted(PRODUCTION_FILES), "labels": labels,
            }), encoding="utf8")
            (test / "release-manifest.json").write_text(json.dumps({
                "production_sha256": hashes,
            }), encoding="utf8")
            subprocess.run(["node", "-e", CHECK], cwd=test, check=True)


CHECK = r"""
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {productionFiles, sourcePath, resourceName} = require('./tests/tooling/source_paths');
const {verifyPreflightBinding, hash} = require('./tests/rendering/wall_compatibility_helpers');
const {files, labels} = require('./expected.json');
const root = process.cwd();
const legacy = path.join(root, 'historical');
assert.deepEqual([...productionFiles].sort(), files);
for (const [name, relative] of Object.entries(labels)) {
  assert.equal(sourcePath(root, name), path.join(root, relative));
  assert.equal(resourceName(relative), name);
  assert.equal(sourcePath(legacy, name), path.join(legacy, name));
}
for (const name of ['quality/access.gd', 'quality/test_quality.gd', 'quality/test_menu.gd']) {
  assert.equal(sourcePath(root, name), path.join(root, name));
}
for (const bad of ['../quality/levels.json', 'quality/../levels.json', 'quality\\levels.json', '/levels.json']) {
  assert.throws(() => sourcePath(root, bad), /Unsafe source path/);
}
const bytes = fs.readFileSync('release-manifest.json');
const manifest = JSON.parse(bytes);
const production = manifest.production_sha256;
function check() { verifyPreflightBinding(root, root, manifest, production, hash(bytes)); }
check();
for (const name of Object.keys(production)) {
  const target = sourcePath(root, name);
  const data = fs.readFileSync(target);
  fs.appendFileSync(target, 'x');
  assert.throws(check, /Checked-out source must match preflight/);
  fs.unlinkSync(target);
  assert.throws(check, {code:'ENOENT'});
  fs.writeFileSync(target, data);
}
check();
console.log('Labels in both layouts:', Object.keys(labels).length,
            'quality sources:', Object.keys(production).length, 'mutation/missing checks:', 2 * Object.keys(production).length);
"""


if __name__ == "__main__":
    unittest.main()
