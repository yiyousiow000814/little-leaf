#!/usr/bin/env bash
set -euo pipefail
umask 077

stage=HOST
work=
cleanup() {
    rc=$?
    if [[ "$rc" != 0 ]]; then
        printf 'CI03_DEPENDENCY_ONLY_FAILED %s\n' "$stage" >&2
        detail=
        if [[ -n "$work" ]]; then
            case "$stage" in
                LOCK) detail="$work/verify-pre.log";;
                INSTALLED_CLOSURE) detail="$work/before.json";;
                CACHE_ARCHIVES) detail="$work/archive-proof.json";;
                REGISTRATION_PROOF) detail="$work/verify-registered.log";;
                NPM_CI)
                    LC_ALL=C grep -Eom1 '^npm (error|ERR!) code [A-Z][A-Z0-9_]{1,28}$' "$work/install.log" >&2 || true
                    ;;
            esac
        fi
        if [[ -n "$detail" && -f "$detail" ]]; then
            LC_ALL=C grep -Exm1 'CI03_CHECK_[A-Z][A-Z0-9_]{2,72}' "$detail" >&2 || true
        fi
    fi
    if [[ -n "$work" ]]; then rm -rf -- "$work"; fi
}
trap cleanup EXIT

[[ "${RUNNER_ARCH:-}" == ARM64 && "$(uname -sm)" == 'Darwin arm64' ]]
export DEVELOPER_DIR=/Applications/Xcode_26.2.app/Contents/Developer
[[ "$(xcodebuild -version 2>/dev/null)" == "$(printf 'Xcode 26.2\nBuild version 17C52')" ]]

stage=NO_EGRESS_GUARD
network_profile='(version 1) (allow default) (deny network*)'
sandbox_exec="$(command -v sandbox-exec)"
"$sandbox_exec" -p "$network_profile" /usr/bin/true >/dev/null 2>&1

stage=ISOLATION
src="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
work="$(mktemp -d "${RUNNER_TEMP:?}/ci03-locked.XXXXXXXX")"
project="$work/project"
cache="$work/npm-cache"
mkdir -m 700 "$project" "$cache" "$work/home" "$work/tmp"
: >"$work/user.npmrc"
: >"$work/global.npmrc"
cp "$src/package.json" "$src/package-lock.json" "$project/"
export APPIUM_HOME="$project"
runner_env=(env -i "HOME=$work/home" "TMPDIR=$work/tmp" "APPIUM_HOME=$project"
    "DEVELOPER_DIR=$DEVELOPER_DIR" "PATH=$work/bin:/usr/bin:/bin:/usr/sbin:/sbin" "LC_ALL=C")

stage=NODE_ARCHIVE
archive="$work/node.tar.gz"
# Do not read caller curl config or follow redirects into a different origin.
curl --disable --proto '=https' --tlsv1.2 --fail --silent --show-error --max-time 90 \
    --output "$archive" https://nodejs.org/dist/v22.23.4/node-v22.23.4-darwin-arm64.tar.gz 2>"$work/node.stderr"
printf '%s  %s\n' c9e1dbc748b33ed2d14f42445191ecaf14c56259c7a9a26d0042c49ec2b66428 "$archive" |
    shasum -a 256 --check - >/dev/null 2>&1
tar -xzf "$archive" --strip-components 1 -C "$work" >"$work/tar.log" 2>&1
node="$work/bin/node"
npm="$work/lib/node_modules/npm/bin/npm-cli.js"
[[ "$("${runner_env[@]}" "$node" -p '[process.version,process.platform,process.arch].join(" ")')" == 'v22.23.4 darwin arm64' ]]
[[ "$("${runner_env[@]}" "$node" "$npm" --version)" == '10.9.9' ]]

stage=LOCK
cd "$project"
python3 "$src/verify.py" inputs "$project" >"$work/verify-pre.log" 2>&1

stage=NPM_CI
"${runner_env[@]}" "$node" "$npm" ci --ignore-scripts --no-audit --no-fund --no-update-notifier \
    --registry=https://registry.npmjs.org/ --strict-ssl=true --userconfig="$work/user.npmrc" \
    --globalconfig="$work/global.npmrc" --cache="$cache" --fetch-retries=0 \
    >"$work/install.log" 2>&1

stage=INSTALLED_CLOSURE
python3 "$src/verify.py" installed "$project" >"$work/before.json" 2>&1
[[ ! -e "$project/node_modules/.cache/appium/extensions.yaml" && ! -L "$project/node_modules/.cache/appium/extensions.yaml" ]]

stage=CACHE_ARCHIVES
python3 "$src/verify.py" archives "$project" "$cache" >"$work/archive-proof.json" 2>&1

stage=DRIVER_INVENTORY
# Inventory only. No server, XCUITest session, Safari, WDA, or simulator.
# The OS sandbox blocks network during the dependency inventory.
"$sandbox_exec" -p "$network_profile" "${runner_env[@]}" "npm_config_offline=true" "npm_config_cache=$cache" \
    "npm_config_userconfig=$work/user.npmrc" "npm_config_globalconfig=$work/global.npmrc" \
    "$node" "$project/node_modules/appium/index.js" driver list --installed --json \
    >"$work/driver.json" 2>"$work/driver.stderr"

stage=REGISTRATION_PROOF
python3 "$src/verify.py" registered "$project" "$work/before.json" "$work/driver.json" >"$work/verify-registered.log" 2>&1
cat "$work/archive-proof.json" "$work/verify-registered.log"
stage=NATIVE_ONLY_BOUND_SOURCE
probe="$src/safari_session_preflight_locked_native.py"
entry="$project/node_modules/appium/index.js"
[[ ! -L "$probe" && -f "$probe" && ! -L "$entry" && -f "$entry" && -x "$entry" ]]
printf '%s  %s\n' 231b7bc5d2fa9032f2f7b62fe09a3aca863f97c8379075ec7615e2180662701b "$probe" |
    shasum -a 256 --check - >/dev/null
[[ "${GITHUB_ACTIONS:-}" == true && "${RUNNER_ENVIRONMENT:-}" == github-hosted ]]

stage=NATIVE_WDA_ONLY
bash "$src/run-native-receipts.sh" "$work/native-receipts.jsonl" \
    "${runner_env[@]}" "GITHUB_ACTIONS=$GITHUB_ACTIONS" "RUNNER_ENVIRONMENT=$RUNNER_ENVIRONMENT" \
    "RUNNER_TEMP=$RUNNER_TEMP" /usr/bin/python3 "$probe" --appium "$entry" \
    --platform iphone --approve-disposable-simulator --native-wda-only
