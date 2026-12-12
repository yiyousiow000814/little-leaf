"""Current Main headless qualification, separate from all frozen captures."""

# Update by review only after matching the exact raw Main bytes to reviewed
# engine evidence. This record must not be generated from the checkout.
# PR #463 guarded idle bin workface reuse on current Main. Verified all
# nine ordinary CI native shard jobs and each archive's published digest.
# The exact synthetic merge passed 161 suites and 50,028,365 checks.
# Work-claim policy and fresh service passed 195 and 96 checks respectively.
# The merged native receipt has SHA-256
# 8aa3c353d551570aab757a838c87c002b27fd784abc94aa3c810449904863811.
# Main SHA256 "7feec1c5ae83cc323d0fee4f81304cad613bf853ebedf65c654b44450bd3c3e7"
# Engine-tested commit "2f739828ee40b1e3a3c8c806d70ddeb7b3a531df"
# Run URL "https://github.com/yiyousiow000814/little-leaf/actions/runs/48818451185"

# PR #534 changed recipe lookup and compatible workstation selection. The
# synthetic merge shares the exact tree of 17792ec. Verified archive digests
# and Main bytes on passing shards 1, 3, 5, 6 and 8. Mail claim/render/UI
# passed 17/75/149 checks, Storage/UI 341/707 and fresh service 171.
# Scoped evidence only. This run failed stale atlas preflight and the dining
# test double on shard 4. Both fixes passed the rerun on 636f1d5 (48920640814).
# Main SHA256 "dc232d09cbf761969aebb6625a1eda836fa74d49690ca885407ca8847751850b"
# Engine-tested commit "24d6a47cd20bbddcb380380cd8f98c4930940f24"
# Run URL "https://github.com/yiyousiow000814/little-leaf/actions/runs/48919958819"

# PR #534 decor icons and labels. Windows Godot 4.6.3 headless matched
# all tracked source hashes on ee10954. Storage/UI 361/707, picking 231,
# fresh service 171, decorate quotes/projection 69/10 and dining 1,087.
# Report SHA256 6583b3c088442200edbe7ab9ba37dd2b5fe188f6facb60e1b47c32e5791f1911.
# Mail claim/render/UI 17/75/149 and Toolbar Help 2,348.
# Report SHA256 d55ed02c3ed0a9e222fc0b1a16145a4ff3b024f676cf8c14898fba9e2d17d167.
# The corresponding hosted run separately rejected the stale atlas manifest.
CURRENT_MAIN_SHA256 = "2ef2b4ab9cfdf6a43fe72570b96c39712039f2c76ae8c2fd3df28b86030c691f"
ENGINE_TESTED_COMMIT = "ee1095482319181755d9a28b6e704ce3e075a3b9"
ENGINE_RUN_URL = "https://github.com/yiyousiow000814/little-leaf/actions/runs/48922290436"
