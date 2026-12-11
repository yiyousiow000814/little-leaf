"""Current Main headless qualification, separate from all frozen captures."""

# Update by review only after matching the exact raw Main bytes to reviewed
# engine evidence. This record must not be generated from the checkout.
# PR #511 gameplay closeout, ordinary PR attempt 1, exact synthetic merge.
# Godot 4.6.3: all 9 native engine jobs passed 161 canonical suite processes.
# Verified all 9 archive sizes, SHA-256 hashes, attempt and identical source maps.
# Merged engine summary SHA-256:
# 3ca9caec7515e345d11f33bb454757703bfa66d3f661a3786ddd6ad6de7760b5
# Headless synthetic behavior only, separate from Web and rendered comparisons.
CURRENT_MAIN_SHA256 = "d02433ad745e4f362c113776598b2682b0f56986dfe14266b229d1f2715b3133"
ENGINE_TESTED_COMMIT = "d8a42d2f0a0b6af4a0242c5a818c0cc17c0e7578"
ENGINE_RUN_URL = "https://github.com/yiyousiow000814/little-leaf/actions/runs/48716957562"
