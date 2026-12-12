"""Current Main headless qualification, separate from all frozen captures."""

# Update by review only after matching the exact raw Main bytes to reviewed
# engine evidence. This record must not be generated from the checkout.
# PR #463 guarded idle bin workface reuse on current Main. Verified all
# nine ordinary CI native shard jobs and each archive's published digest.
# The exact synthetic merge passed 161 suites and 50,028,365 checks.
# Work-claim policy and fresh service passed 195 and 96 checks respectively.
# The merged native receipt has SHA-256
# 8aa3c353d551570aab757a838c87c002b27fd784abc94aa3c810449904863811.
CURRENT_MAIN_SHA256 = "7feec1c5ae83cc323d0fee4f81304cad613bf853ebedf65c654b44450bd3c3e7"
ENGINE_TESTED_COMMIT = "2f739828ee40b1e3a3c8c806d70ddeb7b3a531df"
ENGINE_RUN_URL = "https://github.com/yiyousiow000814/little-leaf/actions/runs/48818451185"
