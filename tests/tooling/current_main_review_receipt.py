"""Current Main headless qualification, separate from all frozen captures."""

# Update by review only after matching the exact raw Main bytes to reviewed
# engine evidence. This record must not be generated from the checkout.
# #489 Decorate untouched floor-claim recovery, ordinary PR attempt 1, exact synthetic merge.
# Godot 4.6.3: Floor claim retry passed 215 checks, and all 12 required native
# suites passed 4,482 checks. All nine archive bytes, sizes and SHA-256 hashes
# matched their API/job identities, manifests and exact source. No diagnostics
# or real player data.
# Floor claim shard 8 artifact 16243317715 engine summary SHA-256:
# 2d00a3e2ae22e8207c9cbd00f1f82b61035f29b7e6397d195407c9d1bd6d8d21
# Headless synthetic behavior only, not browser, full CI, Atlas or historical pixels.
CURRENT_MAIN_SHA256 = "389603f41bb05c1e0ed27af95e77955aefd73bd8c47bbd95cbe0860af097d4f4"
ENGINE_TESTED_COMMIT = "93f770cae5b46671ef1403cf3326a0de9df36f23"
ENGINE_RUN_URL = "https://github.com/yiyousiow000814/little-leaf/actions/runs/48216048818"
