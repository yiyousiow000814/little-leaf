"""Current Main headless qualification, separate from all frozen captures."""

# Update by review only after matching the exact raw Main bytes to reviewed
# engine evidence. This record must not be generated from the checkout.
# #463 guarded bin-workface memo, ordinary PR attempt 1, exact synthetic merge.
# Godot 4.6.3: all nine native shard archives matched their successful jobs,
# GitHub artifact IDs, sizes, SHA-256 digests, exact source, and canonical
# coverage. All 161 native test processes passed with no diagnostics or
# player saves. Mail claim/render/UI and Storage/Storage UI passed 1,049 checks.
# Floor-claim retry passed 270 checks in shard 8 (artifact 16349527059).
# Shard 8 summary SHA-256:
# 5bad5238e4b4b4c66792969aa70e7671aaee224cccc0cc8a54cb5eaa08a2b80f
# Headless synthetic behavior only, not browser, full CI, Atlas or historical pixels.
CURRENT_MAIN_SHA256 = "060378255e8eb21ed13f10f50f435dd89a7571c30b984503817cc6280f890a24"
ENGINE_TESTED_COMMIT = "61e9d70bd9c5a3c8c1de756b7fe348f51d08bb14"
ENGINE_RUN_URL = "https://github.com/yiyousiow000814/little-leaf/actions/runs/48435728510"
