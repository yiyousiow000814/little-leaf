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
# test double on shard 4. Both fixes require a fresh complete CI pass.
CURRENT_MAIN_SHA256 = "dc232d09cbf761969aebb6625a1eda836fa74d49690ca885407ca8847751850b"
ENGINE_TESTED_COMMIT = "24d6a47cd20bbddcb380380cd8f98c4930940f24"
ENGINE_RUN_URL = "https://github.com/yiyousiow000814/little-leaf/actions/runs/48919958819"
