"""Fail-closed installed-dependency evidence for one CI03 darwin/arm64 run."""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tarfile
from urllib.parse import urlsplit

MANIFEST_SHA = "4b38d686fdc49494986a6cae84ba3325471f499d6d75a9f1fb3e0f7c9ce21fd2"
LOCK_SHA = "8ffde215a0795e54d66ab9f625f5ce9050916a86ee70bb4e56bbe56cf5dc1ada"
APPIUM = "3.4.0"
DRIVER = "12.12.2"
DRIVER_NAME = "appium-xcuitest-driver"
DRIVER_ENTRY = "./build/lib/index.js"
TOKEN = re.compile(r"[a-z0-9][a-z0-9._~-]*\Z")
VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:[-+][0-9A-Za-z.+-]+)?\Z")
SRI = re.compile(r"sha512-[A-Za-z0-9+/]{86}==\Z")
NM = "node_modules"
CACHE = Path(NM) / ".cache"
CACHE_FILES = {"extensions.yaml", "package.hash"}


class Rejected(Exception):
    pass


def require(ok, label):
    if not ok:
        raise Rejected(label)


def object_pairs(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, "DUPLICATE_JSON_KEY")
        result[k] = v
    return result


def kind(path):
    try:
        return stat.S_IFMT(path.lstat().st_mode)
    except FileNotFoundError:
        return None


def document(path):
    require(kind(path) == stat.S_IFREG, "INPUT_NOT_REGULAR")
    return path.read_bytes()


def parsed(raw):
    data = json.loads(raw, object_pairs_hook=object_pairs)
    require(isinstance(data, dict), "INVALID_JSON_OBJECT")
    return data


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def name_of(relative):
    bits = relative.split("/")
    i = 0
    while i < len(bits):
        require(bits[i] == NM and i + 1 < len(bits), "LOCK_PACKAGE_PATH")
        i += 1
        label = bits[i]
        if label.startswith("@"):
            require(TOKEN.fullmatch(label[1:]) and i + 1 < len(bits)
                    and TOKEN.fullmatch(bits[i + 1]), "LOCK_PACKAGE_PATH")
            name = label + "/" + bits[i + 1]
            i += 2
        else:
            require(TOKEN.fullmatch(label), "LOCK_PACKAGE_PATH")
            name = label
            i += 1
    return name


def supported_values(row, key, current):
    if key not in row:
        return True
    values = row[key]
    require(isinstance(values, list) and len(values) and all(
        isinstance(v, str) and re.fullmatch(r"!?[a-z0-9_-]+", v) for v in values
    ), "LOCK_PLATFORM_RULE")
    yes = {v for v in values if not v.startswith("!")}
    return f"!{current}" not in values and "!any" not in values and (
        not yes or current in yes or "any" in yes
    )


def rows(root):
    manifest_raw = document(root / "package.json")
    lock_raw = document(root / "package-lock.json")
    require(sha(manifest_raw) == MANIFEST_SHA and sha(lock_raw) == LOCK_SHA,
            "PINNED_INPUT_DIGEST")
    manifest = parsed(manifest_raw)
    lock = parsed(lock_raw)
    require(lock.get("lockfileVersion") == 3 and isinstance(lock.get("packages"), dict),
            "LOCK_NOT_V3")
    locked = lock["packages"]
    root_row = locked.get("")
    require(isinstance(root_row, dict), "LOCK_ROOT_MISSING")
    expected = {"appium": APPIUM, DRIVER_NAME: DRIVER}
    require(manifest.get("dependencies") == expected and root_row.get("dependencies") == expected,
            "DIRECT_PIN_MISMATCH")
    require(not any(field in manifest for field in ("scripts", "workspaces", "overrides")),
            "UNEXPECTED_ROOT_BEHAVIOR")
    out = {}
    for key, row in locked.items():
        if not key:
            continue
        path_name = name_of(key)
        require(isinstance(row, dict) and not any(
            field in row for field in ("link", "inBundle", "bundleDependencies", "bundledDependencies")
        ), "LOCK_LINK_OR_BUNDLE")
        name = row.get("name", path_name)
        require(isinstance(name, str) and name_of(NM + "/" + name) == name,
                "LOCK_PACKAGE_NAME")
        version = row.get("version")
        require(isinstance(version, str) and bool(VERSION.fullmatch(version)), "LOCK_VERSION")
        integrity = row.get("integrity")
        require(isinstance(integrity, str) and bool(SRI.fullmatch(integrity)), "LOCK_INTEGRITY")
        digest = base64.b64decode(integrity[7:], validate=True)
        require(len(digest) == 64 and base64.b64encode(digest).decode() == integrity[7:],
                "LOCK_INTEGRITY")
        remote = row.get("resolved")
        require(isinstance(remote, str) and not any(c.isspace() for c in remote),
                "LOCK_REGISTRY")
        url = urlsplit(remote)
        require(url.scheme == "https" and url.netloc == "registry.npmjs.org" and
                url.path == f"/{name}/-/{name.rsplit('/', 1)[-1]}-{version}.tgz"
                and not url.query and not url.fragment,
                "LOCK_REGISTRY")
        os_ok = supported_values(row, "os", "darwin")
        cpu_ok = supported_values(row, "cpu", "arm64")
        supported = os_ok and cpu_ok
        if supported and "libc" in row:
            raise Rejected("LOCK_DARWIN_LIBC_UNCLASSIFIED")
        if not supported:
            require(row.get("optional") is True, "LOCK_REQUIRED_PLATFORM_CONFLICT")
        extraneous = row.get("extraneous", False)
        require(type(extraneous) is bool, "LOCK_EXTRANEOUS_MARKER")
        normal = row.get("dependencies", {})
        optional = row.get("optionalDependencies", {})
        require(isinstance(normal, dict) and isinstance(optional, dict)
                and all(name_of(NM + "/" + dep) == dep
                        for dep in normal.keys() | optional.keys()),
                "LOCK_DEPENDENCY_SHAPE")
        dependencies = normal.keys() - optional.keys()
        out[key] = (name, version, supported, extraneous, dependencies)
    for package, version in expected.items():
        require(out.get(f"{NM}/{package}", ())[:4] == (package, version, True, False), "DIRECT_ROW_MISMATCH")
    return out


def actual_packages(root, level):
    require(kind(level) == stat.S_IFDIR, "MODULE_TREE_NOT_DIRECTORY")
    for item in sorted(level.iterdir()):
        if item.name in {".bin", ".package-lock.json"} or item == root / CACHE:
            continue
        require(kind(item) == stat.S_IFDIR, "PACKAGE_DIRECTORY_NOT_REGULAR")
        if item.name.startswith("@"):
            require(TOKEN.fullmatch(item.name[1:]), "PACKAGE_SCOPE")
            packages = sorted(item.iterdir())
        else:
            packages = (item,)
        for package in packages:
            require(kind(package) == stat.S_IFDIR, "PACKAGE_DIRECTORY_NOT_REGULAR")
            key = package.relative_to(root).as_posix()
            name_of(key)
            row = parsed(document(package / "package.json"))
            yield key, (row.get("name"), row.get("version"))
            nested = package / NM
            if kind(nested) is not None:
                yield from actual_packages(root, nested)


def line_hash(checksum, *values):
    for value in values:
        data = os.fsencode(value)
        checksum.update(len(data).to_bytes(8, "big"))
        checksum.update(data)


def module_digest(root):
    checksum = hashlib.sha256()
    # Traverse physical entries, never recursively follow a link. npm's executable
    # links are allowed only when they resolve to regular installed module files.
    def visit(path):
        relative = path.relative_to(root)
        if relative == CACHE:
            return
        entry = kind(path)
        name = relative.as_posix()
        if entry == stat.S_IFDIR:
            line_hash(checksum, "dir", name)
            for child in sorted(path.iterdir()):
                visit(child)
        elif entry == stat.S_IFLNK:
            target = path.resolve(strict=True)
            require(path.parent.name == ".bin" and path.parent.parent.name == NM
                    and target.is_relative_to(root / NM) and not target.is_relative_to(root / CACHE)
                    and kind(target) == stat.S_IFREG, "MODULE_SYMLINK")
            line_hash(checksum, "link", name, os.readlink(path))
        elif entry == stat.S_IFREG:
            with path.open("rb") as stream:
                digest = hashlib.sha256()
                for chunk in iter(lambda: stream.read(1048576), b""):
                    digest.update(chunk)
                file_digest = digest.hexdigest()
            line_hash(checksum, "file", name, str(stat.S_IMODE(path.lstat().st_mode)), file_digest)
        else:
            raise Rejected("MODULE_SPECIAL_ENTRY")
    visit(root / NM)
    return checksum.hexdigest()


def cache_check(root, after):
    cache = root / CACHE
    if not after:
        require(kind(cache) is None, "INHERITED_EXTENSION_CACHE")
        return
    require(kind(cache) == stat.S_IFDIR and {p.name for p in cache.iterdir()} == {"appium"},
            "EXTENSION_CACHE_SHAPE")
    app = cache / "appium"
    require(kind(app) == stat.S_IFDIR, "EXTENSION_CACHE_SHAPE")
    entries = {p.name for p in app.iterdir()}
    require("extensions.yaml" in entries and entries <= CACHE_FILES, "EXTENSION_CACHE_SHAPE")
    require(all(kind(app / p) == stat.S_IFREG for p in entries), "EXTENSION_CACHE_SHAPE")


def exact_entry(root, package, relative):
    home = root / NM / package
    path = home / relative
    require(kind(path) == stat.S_IFREG and path.resolve(strict=True) == path
            and path.is_relative_to(home), "ENTRYPOINT_NOT_EXACT")


def installed(root, after=False):
    locked = rows(root)
    cache_check(root, after)
    actual = dict(actual_packages(root, root / NM))
    # A nested lock row physically inside an omitted optional package will also
    # be absent, independent of its own target flags.
    excluded_roots = {key for key, (_, _, supported, _, _) in locked.items() if not supported}
    excluded = excluded_roots | {key for key in locked if any(
        key.startswith(excluded_key + "/node_modules/") for excluded_key in excluded_roots
    )}
    eligible = {key: (name, version) for key, (name, version, _, _, _) in locked.items()
                if key not in excluded}
    marked = {key for key, (_, _, _, extraneous, _) in locked.items()
              if extraneous and key in eligible}
    require(set(eligible) - marked <= actual.keys() <= eligible.keys()
            and all(eligible[key] == value for key, value in actual.items()),
            "INSTALLED_CLOSURE_MISMATCH")
    # npm may drop historical extraneous lock rows; absence is acceptable only
    # if all non-optional declared dependencies still resolve in this tree.
    for owner in actual:
        levels = [owner] + [owner[:m.start()] for m in re.finditer("/node_modules/", owner)][::-1]
        for name in locked[owner][-1]:
            choices = [f"{level}/{NM}/{name}" for level in levels] + [f"{NM}/{name}"]
            require(any(choice in actual for choice in choices), "REQUIRED_DEPENDENCY_MISSING")
    app = parsed(document(root / NM / "appium" / "package.json"))
    driver = parsed(document(root / NM / DRIVER_NAME / "package.json"))
    require(app.get("bin") == {"appium": "index.js"}, "APPIUM_ENTRY_METADATA")
    require(driver.get("main") == DRIVER_ENTRY and driver.get("exports", {}).get(".", {}).get("import")
            == DRIVER_ENTRY and driver.get("appium", {}).get("driverName") == "xcuitest",
            "DRIVER_ENTRY_METADATA")
    exact_entry(root, "appium", "index.js")
    exact_entry(root, DRIVER_NAME, DRIVER_ENTRY)
    return {"installed": len(actual), "platform_excluded": len(excluded),
            "extraneous_omitted": len(marked - actual.keys()),
            "extraneous_present": len(marked & actual.keys()),
            "lock_sha256": LOCK_SHA, "manifest_sha256": MANIFEST_SHA,
            "module_tree_sha256": module_digest(root)}


def archive_proof(root, cache):
    rows(root)
    lock = parsed(document(root / "package-lock.json"))["packages"]
    proof = {}
    for package, entry in (("appium", "index.js"), (DRIVER_NAME, DRIVER_ENTRY[2:])):
        direct = f"{NM}/{package}"
        expected = base64.b64decode(lock[direct]["integrity"][7:], validate=True)
        h = expected.hex()
        package_tgz = cache / "_cacache/content-v2/sha512" / h[:2] / h[2:4] / h[4:]
        require(kind(package_tgz) == stat.S_IFREG, "REGISTRY_CACHE_CONTENT_MISSING")
        require(package_tgz.resolve(strict=True) == package_tgz
                and 0 < package_tgz.stat().st_size <= 64 * 2**20,
                "REGISTRY_CACHE_CONTENT_NOT_PHYSICAL")
        got = hashlib.sha512()
        with package_tgz.open("rb") as archive:
            for block in iter(lambda: archive.read(2**20), b""):
                got.update(block)
        require(got.digest() == expected, "REGISTRY_ARCHIVE_INTEGRITY")
        targets = {f"package/{f}": f for f in ("package.json", entry)}
        found = {}
        total = 0
        with tarfile.open(package_tgz, "r|gz") as source:
            for index, member in enumerate(source):
                total += member.size
                require(index < 100000 and 0 <= total <= 256 * 2**20, "REGISTRY_ARCHIVE_BOUNDS")
                if member.name not in targets:
                    continue
                rel = targets[member.name]
                require(rel not in found and member.isfile() and 0 < member.size <= 8 * 2**20,
                        "REGISTRY_ENTRYPOINT_MEMBER")
                local_path = root / direct / rel
                exact_entry(root, package, rel)
                require(local_path.stat().st_size == member.size, "REGISTRY_MEMBER_MISMATCH")
                stream = source.extractfile(member)
                require(stream is not None, "REGISTRY_ENTRYPOINT_MEMBER")
                with stream:
                    content_hash = sha(stream.read(member.size + 1))
                require(content_hash == sha(document(local_path)), "REGISTRY_MEMBER_MISMATCH")
                found[rel] = content_hash
        require(set(found) == set(targets.values()), "REGISTRY_ENTRYPOINT_MEMBER")
        proof[package] = {"archive_sha512": h, "manifest_sha256": found["package.json"],
                          "entrypoint_sha256": found[entry]}
    return proof


def registered(root, before, cli):
    tree = installed(root, after=True)
    require(tree == before, "POST_LIST_TREE_MISMATCH")
    require(set(cli) == {"xcuitest"} and isinstance(cli["xcuitest"], dict),
            "REGISTERED_DRIVER_SET")
    driver = cli["xcuitest"]
    require(driver.get("installed") is True and driver.get("pkgName") == DRIVER_NAME
            and driver.get("version") == DRIVER, "REGISTERED_DRIVER_IDENTITY")
    value = driver.get("installPath")
    require(isinstance(value, str) and Path(value).is_absolute()
            and Path(value).resolve(strict=True) == root / NM / DRIVER_NAME,
            "REGISTERED_DRIVER_PATH")
    return dict(tree, appium=APPIUM, xcuitest=DRIVER, registration="verified",
                evidence="dependency-install-only")


def main(argv):
    stage, project, *extra = argv
    root = Path(project).resolve(strict=True)
    require(kind(root) == stat.S_IFDIR, "PROJECT_MISSING")
    if stage == "inputs" and not extra:
        print(json.dumps({"lock_rows": len(rows(root)), "lock_sha256": LOCK_SHA,
                          "manifest_sha256": MANIFEST_SHA}, sort_keys=True))
    elif stage == "installed" and not extra:
        print(json.dumps(installed(root), sort_keys=True))
    elif stage == "archives" and len(extra) == 1:
        cache = Path(extra[0]).resolve(strict=True)
        print(json.dumps(archive_proof(root, cache), sort_keys=True))
    elif stage == "registered" and len(extra) == 2:
        print(json.dumps(registered(root, *(parsed(document(Path(p))) for p in extra)),
                         sort_keys=True))
    else:
        raise Rejected("UNRECOGNIZED_PHASE")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Rejected as exc:
        sys.exit(f"CI03_CHECK_{exc}")
    except (OSError, ValueError, TypeError, AttributeError, RuntimeError, tarfile.TarError):
        sys.exit("CI03_CHECK_DEPENDENCY_EVIDENCE_UNREADABLE")
