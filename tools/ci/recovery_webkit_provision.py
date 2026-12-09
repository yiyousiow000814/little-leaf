"""Provision the ordinary-PR WebKit package closure from signed Ubuntu Noble indexes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import stat
import sys
import tempfile
import time
from urllib.parse import unquote

PW_BUNDLE = "549070af3acabb3efcc4f55bfe6210f9f7c2fcf633cf7eaa59bfe60719969171"
DIRECT = "45487ecacfe2fef11e6902c5f800a7f58f48fbf8b304ea411e76c93ee8f33d15"
KEYRING = "/usr/share/keyrings/ubuntu-archive-keyring.gpg"
ARCHIVE_URI = "https://archive.ubuntu.com/ubuntu"
SECURITY_URI = "https://security.ubuntu.com/ubuntu"

APT_CAPTURE_GRACE_SECONDS = 8
REFRESH_BUDGET_SECONDS = 75
FIRST_REFRESH_SECONDS = 50
FETCH_BUDGET_SECONDS = 100
FIRST_FETCH_SECONDS = 65


def direct_dependency_names(bundle):
    raw = bundle.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PW_BUNDLE:
        raise ValueError("Unexpected pinned Playwright core bundle hash")
    section = raw.decode().split('"ubuntu24.04-x64": {', 1)[1].split("lib2package:", 1)[0]
    groups = dict(re.findall(r"(tools|webkit): \[([\s\S]*?)\],", section))
    if set(groups) != {"tools", "webkit"}:
        raise ValueError("Pinned Playwright dependency groups absent")
    names = sorted(set(re.findall(r'"([a-z0-9.+-]+)"', groups["tools"] + groups["webkit"])))
    if len(names) != 61 or hashlib.sha256(("\n".join(names) + "\n").encode()).hexdigest() != DIRECT:
        raise ValueError("Unexpected Playwright Noble dependency request")
    return names

def operations(stdout):
    lines = stdout.splitlines()
    # This exact Noble security transaction can transiently break dbus while
    # dbus-daemon and dbus-bin are unpacked. Defer accepting its two markers
    # until the entire signed plan has the exact seven install/configure rows.
    dbus_before = "1.14.10-4ubuntu4.1"
    dbus_after = "1.14.10-4ubuntu4.2"
    dbus_arches = {
        "dbus": "amd64", "dbus-daemon": "amd64", "dbus-bin": "amd64",
        "dbus-system-bus-common": "all", "dbus-session-bus-common": "all",
        "dbus-user-session": "amd64", "libdbus-1-3": "amd64",
    }
    # apt can report the same exact version in both signed pockets. Require a
    # coherent, captured origin label for the entire annotated group.
    pockets = ("Ubuntu:24.04/noble-security",
               "Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security")
    dbus_targets = {pocket: {pkg: f"({dbus_after} {pocket} [{arch}])"
                             for pkg, arch in dbus_arches.items()} for pocket in pockets}
    dbus_installs = {pocket: {pkg: f"Inst {pkg} [{dbus_before}] {target}"
                              for pkg, target in targets.items()} for pocket, targets in dbus_targets.items()}
    dbus_markers = {installs[pkg] + " [dbus:amd64 ]": (pocket, pkg)
                    for pocket, installs in dbus_installs.items() for pkg in ("dbus-daemon", "dbus-bin")}
    deferred = set()
    dbus_pocket = None
    result = {}
    for line in lines:
        if re.match(r"^(Remv|Purg) ", line):
            raise ValueError("Package removal is out of scope")
        if (line.startswith(("E:", "The following packages have unmet dependencies:",
                             "The following held packages will be changed:"))
                or re.fullmatch(r"Conf [\w.+:-]+ broken(?: .*)?", line)):
            raise ValueError("APT solver reported an unresolved or held operation: " + line)
        if not line.startswith("Inst "):
            continue
        # Only empty annotations are ordinarily permitted.
        if line in dbus_markers:
            pocket, pkg = dbus_markers[line]
            if dbus_pocket is not None and dbus_pocket != pocket:
                raise ValueError("Mixed source labels for the transient DBus transaction")
            dbus_pocket = pocket
            deferred.add(pkg)
            line = dbus_installs[pocket][pkg]
        m = re.fullmatch(r"Inst ([\w.+:-]+)(?: \[([^\]]+)\])? \(([^ ]+)(?: .*)?\)(?: \[\])?", line)
        if not m or m[1] in result:
            raise ValueError("Unrecognized or duplicate APT operation: " + line)
        result[m[1]] = {"from": m[2], "to": m[3]}
    if deferred:
        last_install, first_configure = -1, len(lines)
        for pkg, inst in dbus_installs[dbus_pocket].items():
            allowed = {inst, inst + " []"}
            if pkg in deferred:
                allowed.add(inst + " [dbus:amd64 ]")
            # Include architecture-qualified aliases in duplicate detection, but
            # only the exact historical operation rows can satisfy the closure.
            inst_rows = [(i, row) for i, row in enumerate(lines) if row.startswith("Inst ")
                         and row.split(" ", 2)[1].split(":", 1)[0] == pkg]
            conf_rows = [(i, row) for i, row in enumerate(lines) if row.startswith("Conf ")
                         and row.split(" ", 2)[1].split(":", 1)[0] == pkg]
            if (len(inst_rows) != 1 or inst_rows[0][1] not in allowed or len(conf_rows) != 1
                    or conf_rows[0][1] != f"Conf {pkg} {dbus_targets[dbus_pocket][pkg]}"):
                raise ValueError("Incomplete or changed transient DBus transaction: " + pkg)
            last_install = max(last_install, inst_rows[0][0])
            first_configure = min(first_configure, conf_rows[0][0])
        if first_configure <= last_install:
            raise ValueError("Transient DBus configuration before the full install group")
    return result

def isolated_config(root):
    parts = root / "conf.d"
    parts.mkdir()
    sources = root / "ubuntu.sources"
    # Same archive suites/components as the tested runner, but never third-party repos;
    # base/backports/updates and security keys use Ubuntu's official keyring only.
    def section(url, suites):
        return f"""Types: deb
URIs: {url}
Suites: {suites}
Components: main restricted universe multiverse
Architectures: amd64
Signed-By: {KEYRING}
"""
    sources.write_text(section(ARCHIVE_URI, "noble noble-updates noble-backports")
                       + "\n" + section(SECURITY_URI, "noble-security"))
    for name in ("lists", "cache", "cache/archives"):
        (root / name).mkdir()
    conf=root/"apt.conf"
    conf.write_text(f'''Dir::Etc::parts "{parts}";
Dir::Etc::main "{root}/nonexistent-apt-main.conf";
Dir::Etc::sourcelist "{sources}";
Dir::Etc::sourceparts "{parts}";
Dir::State::lists "{root}/lists";
Dir::Cache "{root}/cache";
Dir::Cache::archives "{root}/cache/archives";
Acquire::Languages "none";
Acquire::https::Timeout "20";
Acquire::https::Verify-Peer "true";
Acquire::https::Verify-Host "true";
Acquire::https::AllowRedirect "false";
Acquire::AllowInsecureRepositories "false";
APT::Get::AllowUnauthenticated "false";
Acquire::Retries "0";
Acquire::Check-Valid-Until "true";
APT::Update::Error-Mode "any";
''')
    return conf
def capture(receipts, name, command, max_seconds, **opts):
    start=time.monotonic()
    try:
        with (receipts/(name+".log")).open("w") as log:
            job=subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, text=True, timeout=max_seconds,
                               env={**os.environ, "LC_ALL":"C"}, **opts)
        job.check_returncode()
        return (receipts/(name+".log")).read_text()
    finally:
        (receipts/(name+".seconds")).write_text(f"{time.monotonic()-start:.3f}\n")
def root_apt(conf, max_seconds, exe, *args):
    # Explicit env argument crosses sudo's env reset without editing sudoers or /etc/apt.
    return ("sudo", "-n", "/usr/bin/timeout", "--kill-after=5s", str(max_seconds),
            "/usr/bin/env", f"APT_CONFIG={conf}", "LC_ALL=C", "DEBIAN_FRONTEND=noninteractive",
            exe, *args)

def refresh_webkit_indexes(apt_phase):
    # Reuse the same isolated signed configuration. A successful full update
    # is required before the solver can inspect any lists.
    deadline = time.monotonic() + REFRESH_BUDGET_SECONDS
    try:
        apt_phase("webkit-apt-refresh", FIRST_REFRESH_SECONDS, "update")
    except subprocess.CalledProcessError as error:
        # GNU timeout only; normal APT errors (including signature/hash
        # rejection), capture timeouts and hard kills never retry.
        if error.returncode != 124:
            raise
        remaining = int(deadline - time.monotonic()) - APT_CAPTURE_GRACE_SECONDS
        if remaining <= 0:
            raise
        print("Retrying timed-out WebKit index refresh once with the same signed APT configuration",
              file=sys.stderr)
        apt_phase("webkit-apt-refresh-retry", remaining, "update")


def fetch_webkit_packages(apt_phase, install, names):
    # Keep the same private signed indexes and APT archive/partial cache. APT
    # checks all required bytes against those indexes before the offline install.
    command = (*install, "--download-only", "-y", *names)
    deadline = time.monotonic() + FETCH_BUDGET_SECONDS
    try:
        apt_phase("webkit-apt-fetch", FIRST_FETCH_SECONDS, *command)
    except subprocess.CalledProcessError as error:
        # 124 is GNU timeout. Never retry APT's normal errors, including failed
        # integrity checks, or retry after a hard kill/outer process timeout.
        if error.returncode != 124:
            raise
        remaining = int(deadline - time.monotonic()) - APT_CAPTURE_GRACE_SECONDS
        if remaining <= 0:
            raise
        print("Retrying timed-out WebKit download once with the same signed APT cache", file=sys.stderr)
        apt_phase("webkit-apt-fetch-retry", remaining, *command)


def require_installed(name, expected_version=None):
    row = subprocess.check_output(("dpkg-query", "-W", "-f=${db:Status-Status}\t${Version}", name),
                                  text=True, timeout=10).split("\t")
    if len(row) != 2 or row[0] != "installed" or (expected_version is not None and row[1] != expected_version):
        raise ValueError("Required WebKit package absent or version changed: " + name)


# The warm path has no package-network fallback. Apt still establishes trust:
# it refreshes the existing signed sources, solves, and names its archive files.
MAX_ARCHIVE_BYTES = 768 * 1024 * 1024
PKG_KEY = re.compile(r"[a-z0-9][a-z0-9+.-]*(?::(?:amd64|all))?")
PKG_VERSION = re.compile(r"[0-9][A-Za-z0-9:.+~_-]*")
DEB_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9.+_~%:-]*[.]deb")
POOL_NAME = re.compile(r"pool/(?:main|restricted|universe|multiverse)/[A-Za-z0-9+._~%-]+/[A-Za-z0-9+._~%-]+/[A-Za-z0-9+._~%-]+[.]deb")
SHA256 = re.compile(r"[0-9a-f]{64}")


def artifact_identity(sources, core):
    identity = {k: os.environ.get(k, "") for k in (
        "GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "ImageOS", "ImageVersion",
    )}
    if (identity["GITHUB_REPOSITORY"] != "yiyousiow000814/little-leaf"
            or os.environ.get("GITHUB_EVENT_NAME") != "pull_request"
            or not re.fullmatch(r"[0-9a-f]{40}", identity["GITHUB_SHA"])
            or any(not re.fullmatch(r"[1-9][0-9]*", identity[k])
                   for k in ("GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT"))
            or identity["ImageOS"] != "ubuntu24" or not identity["ImageVersion"]):
        raise ValueError("Expected exact first-party Noble runner and CI attempt")
    for label, path in {
        "dpkg_status_sha256": Path("/var/lib/dpkg/status"),
        "sources_sha256": sources,
        "keyring_sha256": Path(KEYRING),
        "apt_sha256": Path("/usr/bin/apt-get"),
        "apt_cache_sha256": Path("/usr/bin/apt-cache"),
        "playwright_bundle_sha256": core / "lib/coreBundle.js",
    }.items():
        with path.open("rb") as stream:
            identity[label] = hashlib.file_digest(stream, "sha256").hexdigest()
    return identity


def live_package_rows(selected, uri_text, index_text):
    """Join Apt's own archive names to SHA256 from its authenticated package records."""
    archives = {}
    for line in uri_text.splitlines():
        if not line.startswith("'"):
            continue
        match = re.fullmatch(r"'([^']+)' ([^ ]+) ([1-9][0-9]*)(?: [^ ]+)?", line)
        if not match:
            raise ValueError("Invalid APT planned archive URI")
        uri, name, size = match.groups()
        origin = next((item for item in (ARCHIVE_URI, SECURITY_URI)
                       if uri.startswith(item + "/")), None)
        path = unquote(uri[len(origin)+1:]) if origin else ""
        if (not POOL_NAME.fullmatch(path) or not DEB_NAME.fullmatch(name)
                or name in archives or int(size) > MAX_ARCHIVE_BYTES
                or "%2f" in name.lower() or "%5c" in name.lower()):
            raise ValueError("Unknown APT archive source, name, or size")
        archives[name] = {"origin": origin, "path": path, "size": int(size)}
    if len(archives) != len(selected) or sum(r["size"] for r in archives.values()) > MAX_ARCHIVE_BYTES:
        raise ValueError("Planned archive does not cover full bounded solver closure")

    selectors = {}
    base_to_keys = {}
    for key, op in selected.items():
        if not PKG_KEY.fullmatch(key) or not PKG_VERSION.fullmatch(op["to"]):
            raise ValueError("Unexpected package selector")
        base_to_keys.setdefault(key.split(":")[0], []).append(key)
    for stanza in re.split(r"\r?\n[ \t]*\r?\n", index_text):
        fields = {}
        for line in stanza.splitlines():
            if not line or line[:1].isspace() or ":" not in line:
                continue
            key, value = line.split(":", 1)
            if key not in {"Package", "Version", "Architecture", "Filename", "SHA256", "Size"}:
                continue
            if key in fields:
                raise ValueError("Repeated signed index package field")
            fields[key] = value.strip()
        if not fields or "Filename" not in fields:
            continue  # apt-cache can also emit the installed-status row.
        for key in base_to_keys.get(fields.get("Package"), ()):
            arch = fields.get("Architecture")
            explicit_arch = key.partition(":")[2]
            if (fields.get("Version") != selected[key]["to"] or arch not in {"all", "amd64"}
                    or (explicit_arch and arch != explicit_arch)):
                continue
            record = (fields["Filename"], fields.get("Size"), fields.get("SHA256"), arch)
            selectors.setdefault(key, set()).add(record)

    result = {}
    for name, archive in archives.items():
        wanted = [(key, record) for key, options in selectors.items() for record in options
                  if (record[0] == archive["path"] and record[1] == str(archive["size"]))]
        if len(wanted) != 1:
            raise ValueError("APT archive lacks a unique signed package/version/architecture row")
        key, (_, _, digest, arch) = wanted[0]
        if key in result or digest is None or not SHA256.fullmatch(digest):
            raise ValueError("Duplicate package or absent signed archive SHA256")
        result[key] = {**archive, "name": name, "sha256": digest, "arch": arch,
                       "version": selected[key]["to"]}
    if result.keys() != selected.keys():
        raise ValueError("APT package records do not close the solver plan")
    return result


def export_or_restore_packages(source, target, records, *, source_is_apt=False):
    """Verify the full inventory before committing any bytes to runner's Apt cache."""
    wanted = {p["name"]: p for p in records.values()}
    if source.is_symlink() or not source.is_dir():
        raise ValueError("Missing or aliased package directory")
    entries = {p.name: p for p in source.iterdir()}
    if source_is_apt:
        entries = {k: v for k, v in entries.items() if k not in {"lock", "partial"}}
    if entries.keys() != wanted.keys():
        raise ValueError("Missing or extra WebKit archive member")
    staged = []
    try:
        for name, item in sorted(entries.items()):
            path = target / (name + ".verified")
            digest = hashlib.sha256()
            fd = os.open(item, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
            with os.fdopen(fd, "rb") as reader:
                info = os.fstat(fd)
                if not stat.S_ISREG(info.st_mode) or info.st_size != wanted[name]["size"]:
                    raise ValueError("Invalid WebKit archive size or type")
                with path.open("xb") as writer:
                    staged.append((path, target / name))
                    size = 0
                    for chunk in iter(lambda: reader.read(1024 * 1024), b""):
                        size += len(chunk)
                        if size > wanted[name]["size"]:
                            raise ValueError("WebKit archive grew during verification")
                        digest.update(chunk)
                        writer.write(chunk)
                if size != wanted[name]["size"] or digest.hexdigest() != wanted[name]["sha256"]:
                    raise ValueError("WebKit archive differs from active signed SHA256")
        for checked, final in staged:
            checked.replace(final)
    finally:
        for checked, _ in staged:
            checked.unlink(missing_ok=True)


def fetch_or_restore(apt_phase, cache_probe, install, names, selected, root, out,
                     *, prepare=None, consume=None, identity=None):
    archives = root / "cache/archives"
    if prepare is None and consume is None:
        if selected:
            fetch_webkit_packages(apt_phase, install, names)
        return
    if not selected:
        records = {}
    else:
        planned = apt_phase("webkit-apt-archive-plan", 15, *install,
                            "--download-only", "--print-uris", "-y", *names)
        query = [f"{name}={operation['to']}" for name, operation in selected.items()]
        records = live_package_rows(selected, planned, cache_probe(query))
    receipt = {"identity": identity, "operations": selected, "records": records}
    if prepare is not None:
        if selected:
            fetch_webkit_packages(apt_phase, install, names)
        prepare.mkdir(parents=True, exist_ok=False)
        packages = prepare / "packages"
        packages.mkdir()
        export_or_restore_packages(archives, packages, records, source_is_apt=True)
        (prepare / "manifest.json").write_text(json.dumps(receipt, sort_keys=True) + "\n")
    else:
        if consume.is_symlink() or set(p.name for p in consume.iterdir()) != {"manifest.json", "packages"}:
            raise ValueError("Unexpected WebKit offer inventory")
        manifest = consume / "manifest.json"
        fd = os.open(manifest, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        with os.fdopen(fd, "rb") as stream:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise ValueError("Invalid WebKit manifest")
            raw = stream.read(256 * 1024 + 1)
        if len(raw) > 256 * 1024 or raw != (json.dumps(receipt, sort_keys=True) + "\n").encode():
            raise ValueError("WebKit offer differs from current exact signed closure or executor")
        export_or_restore_packages(consume / "packages", archives, records)
    (out / "webkit-bundle-verified.json").write_text(json.dumps(receipt, sort_keys=True) + "\n")


def main(core, out, *, prepare=None, consume=None):
    out.mkdir(parents=True, exist_ok=True)
    if platform.freedesktop_os_release().get("VERSION_CODENAME") != "noble" or platform.machine() != "x86_64":
        raise ValueError("Expected Ubuntu Noble x64")
    if json.loads((core/"package.json").read_text())["version"] != "1.63.0":
        raise ValueError("Unpinned Playwright version")
    browsers = json.loads((core/"browsers.json").read_text())["browsers"]
    revisions = {b["name"]: b for b in browsers if b["name"] in {"webkit", "ffmpeg"}}
    if (revisions.get("webkit", {}).get("revision") != "2359"
            or revisions["webkit"].get("browserVersion") != "26.6"
            or revisions.get("ffmpeg", {}).get("revision") != "1011"):
        raise ValueError("Unexpected Playwright WebKit or FFmpeg build")
    if not Path(KEYRING).is_file():
        raise ValueError("Missing Ubuntu archive keyring")
    names = direct_dependency_names(core/"lib/coreBundle.js")
    (out/"webkit-direct-package-names.txt").write_text("\n".join(names)+"\n")
    (out/"browser-revisions.json").write_text(json.dumps(revisions, indent=2)+"\n")
    # Root APT owns files it creates; the hosted runner disposes of this isolated scratch.
    root = Path(tempfile.mkdtemp(prefix="recovery-webkit-noble-", dir="/tmp"))
    root.chmod(0o755)  # _apt may traverse public inputs, not write the config.
    conf = isolated_config(root)

    def apt_phase(name, seconds, *args):
        return capture(out, name, root_apt(conf, seconds, "/usr/bin/apt-get", *args),
                       seconds + APT_CAPTURE_GRACE_SECONDS)

    effective = capture(out, "apt-effective",
                        root_apt(conf, 8, "/usr/bin/apt-config", "dump"), 16)
    if str(root/"ubuntu.sources") not in effective or any(
        x in effective for x in ("packages.microsoft.com", "Pre-Invoke", "Post-Invoke",
                                 'AllowInsecureRepositories "true"', 'AllowUnauthenticated "true"')
    ):
        raise ValueError("Unexpected effective APT sources, trust, or hooks")
    (out/"apt-official-sources.txt").write_text((root/"ubuntu.sources").read_text())
    refresh_webkit_indexes(apt_phase)
    install = ("install", "--no-remove", "--no-install-recommends")
    selected = operations(apt_phase("webkit-apt-solver", 15, "-s", *install, *names))
    (out/"webkit-transaction.json").write_text(json.dumps({
        "image": os.getenv("ImageVersion"), "selected": selected,
        "scope": "Ubuntu-only fresh signed indexes; no alternate package source"
    }, sort_keys=True, indent=2)+"\n")
    identity = artifact_identity(root / "ubuntu.sources", core) if prepare or consume else None

    def cache_probe(query):
        cmd = root_apt(conf, 15, "/usr/bin/apt-cache", "-o", "APT::Cache::ShowVirtuals=false", "show", *query)
        metadata = subprocess.check_output(cmd, text=True, timeout=15 + APT_CAPTURE_GRACE_SECONDS)
        if len(metadata) > 8 * 1024 * 1024:
            raise ValueError("APT package metadata exceeds bound")
        return metadata

    # The sole signed source set is unchanged through solve, fetch, and install.
    # Once a warm archive is requested, mismatch never falls back to network.
    fetch_or_restore(apt_phase, cache_probe, install, names, selected, root, out,
                     prepare=prepare, consume=consume, identity=identity)
    if identity is not None and artifact_identity(root / "ubuntu.sources", core) != identity:
        raise ValueError("Executor or dpkg state changed during WebKit package verification")
    if prepare is not None:
        return  # Preparation is not system installation or Recovery acceptance.
    if selected:
        apt_phase("webkit-apt-install", 60, *install, "--no-download", "-y", *names)
    for pkg in names:
        require_installed(pkg)
    for pkg, op in selected.items():
        require_installed(pkg, op["to"])
    loaded = []
    for name in ("libgstlibav.so", "libgstplayback.so", "libgstsoup.so"):
        path = Path("/usr/lib/x86_64-linux-gnu/gstreamer-1.0") / name
        if not path.is_file():
            raise ValueError("Required media plugin missing: " + name)
        result = subprocess.check_output(("/usr/bin/ldd", str(path)), text=True, timeout=10)
        if "not found" in result:
            raise ValueError("Missing media plugin dependency: " + name)
        loaded.append(name + "\n" + result)
    (out/"gstreamer-ldd.txt").write_text("\n".join(loaded))

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("core", type=Path)
    cli.add_argument("out", type=Path)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--prepare", type=Path)
    mode.add_argument("--consume", type=Path)
    args = cli.parse_args()
    main(args.core, args.out, prepare=args.prepare, consume=args.consume)
