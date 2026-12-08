# Historical evidence retention receipt

DOC10 audited Git objects at main `58fd4b0e394725ab36a97219ae219640b9241587`. Scope starts at the [historical evidence index](../testing/history/README.md), the [0.1.5-dev.1 source notes](history/repository-notes.md) and [manifest](history/SOURCE_MANIFEST.json), and the [0.1.10a overlay manifest](../release/history/010a-release-overlay-provenance.json). Counts below cover the archived files from the three migrations, their source attestations and the separate October roadmap index.

| Migration on main | Archive moves | Verification |
| --- | ---: | --- |
| [#27](https://github.com/yiyousiow000814/little-leaf/commit/f92a85195987ffcda99712f8bf3c501907adf3a9) | 48 | All byte-identical from the original paths into `docs/archive/`, including the root source manifest. |
| [#132](https://github.com/yiyousiow000814/little-leaf/commit/cbf402fbfa118f99434e55610873ce3dc1b3950c) | 40 | 36 byte-identical. The design plan updates relative links. Three environment records carry the migration's privacy redactions. The [coverage index](../testing/history/10a-011-pr-coverage.md) was copied into the archive with a historical-status note. |
| [#136](https://github.com/yiyousiow000814/little-leaf/commit/94cde714dd2742f399b70bb9ea9819eff9419510) | 89 | 85 byte-identical. The environment source history, design plan, source notes and coverage index update relative links. The archive index was replaced by the historical evidence index. The license guide's provisions now appear in [Assets and licenses](../art-audio/README.md). |

## Retention and exceptions

- Traced 89 distinct destinations to their original paths in 36 commits. Each original blob matched its first move's input and each final move's output matched the audited main blob. From original to current, 83 are byte-identical. The five archive destinations contain 41 art/audio files, one design file, four development files, three release files and 40 testing files. The two tracked QA output placeholders are retained.
- Six destinations differ from their first archive inputs. The [environment source history](../art-audio/history/environment-010-source-history.md), `environment-010/references.json` and `environment-010/validation.json` preserve a sanitized public record. The JSON comparison retained all fields and values outside the documented privacy substitutions, with line endings normalized for comparison. The design plan and source notes have link-only edits. The coverage index retains all 76 outcome rows and the full original body from [#122](https://github.com/yiyousiow000814/little-leaf/commit/93a4221b1f88ba930bdf9e6f92c976a022d57ffc), preceded by its archival note. No unexplained difference surfaced in the accessible migration pairs.
- The published [0.1.5-dev.1 tag](https://github.com/yiyousiow000814/little-leaf/commit/5658420983244c7b5799f599934809ca72532338) matches all 203 public SHA-256 entries. The baseline and public tables agree on 195 entries. The eight differences are exactly the documented publication redactions. The unredacted originals behind those eight checksums and the private environment attachments were unavailable for independent verification. The Noto Sans and Nunito notices, Tabler license, GeneralUser GS license, music release notice and music provenance addendum each retain the same tagged Git blob under `game/assets/`.
- The overlay manifest moved byte-for-byte from `docs/010a-release-overlay-provenance.json`. All 15 recorded paths and SHA-256 values match the historical [#101 merge](https://github.com/yiyousiow000814/little-leaf/commit/af68d236d56173e49860612c006f999ef2d1d4d5). Both named remote bases and both reused PR commits resolve. The two manifest-listed local bases (`b36e0ce2` and `d15ca7b1`) were unavailable in GitHub's repository objects. The 15 hashes were verified against the merged historical source.
- [#434](https://github.com/yiyousiow000814/little-leaf/commit/5a7df04bd659b68acf9d06b5b407be3e934239d0) added an [October roadmap index](../release/history/roadmap-status-2026-10.md). Its own blob is unchanged, and the pinned original roadmap resolves to blob `ba3a44a49cf0f1322459acbff46fba3d9e0e1ba4`. The corrected stove allocation anchor exists in the same frozen revision.

The accessible retention checks passed. Verification of the unavailable originals remains open.

## Reproduce from the repository root

These commands read Git objects without checking out historical source, contacting services, or printing private contents. Use a clone containing the referenced history and tag. The checks use Git plumbing and SHA-256 for these historical manifests.

```sh
audit=58fd4b0e394725ab36a97219ae219640b9241587
for migration in f92a85195987 cbf402fbfa11 94cde714dd27; do
  git diff -M --name-status --diff-filter=R "$migration^" "$migration" -- docs SOURCE_MANIFEST.json
done
# For each archived rename above, use its actual old and new paths.
# The first log entry identifies the original commit. Repeat across successive moves.
git log --reverse --diff-filter=A --format=%H f92a85195987^ -- SOURCE_MANIFEST.json
git rev-parse 0.1.5-dev.1:SOURCE_MANIFEST.json \
  f92a85195987:docs/archive/SOURCE_MANIFEST.json \
  94cde714dd27:docs/development/history/SOURCE_MANIFEST.json \
  "$audit:docs/development/history/SOURCE_MANIFEST.json"
git rev-parse af68d236d561:docs/010a-release-overlay-provenance.json \
  "$audit:docs/release/history/010a-release-overlay-provenance.json"
git rev-parse e10a02e2:docs/roadmap.md
```

```sh
python3 - "$audit" <<'PY'
import hashlib
import json
import subprocess
import sys

def blob(ref, path):
    return subprocess.check_output(["git", "cat-file", "blob", f"{ref}:{path}"])

audit = sys.argv[1]
baseline = json.loads(blob(audit, "docs/development/history/SOURCE_MANIFEST.json"))
original = baseline["baseline_production_sha256"]
published = baseline["public_production_sha256"]
assert original.keys() == published.keys() and len(published) == 203
assert len(baseline["public_documentation_redactions"]) == 8
assert {p for p in published if original[p] != published[p]} == {
    row["path"] for row in baseline["public_documentation_redactions"]
}
overlay = json.loads(blob(audit, "docs/release/history/010a-release-overlay-provenance.json"))
assert len(overlay["files"]) == 15
for ref, files in (("0.1.5-dev.1", published), ("af68d236d561", overlay["files"])):
    failures = [p for p, h in files.items() if hashlib.sha256(blob(ref, p)).hexdigest() != h]
    assert not failures, failures
    print(f"{ref}: {len(files)} historical paths match")

for path in ("fonts/NOTICE.txt", "fonts/Nunito-OFL.txt", "ui/wood_hud/icons/LICENSE",
             "audio/GeneralUser-GS-LICENSE.txt", "audio/NEW_RELEASE_MUSIC_NOTICE.txt",
             "audio/MUSIC_PROVENANCE_ADDENDUM.json"):
    assert blob("0.1.5-dev.1", f"assets/{path}") == blob(audit, f"game/assets/{path}"), path
PY
```
