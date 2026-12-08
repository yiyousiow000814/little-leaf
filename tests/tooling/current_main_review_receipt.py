"""Current Main headless qualification, separate from all frozen captures."""

# Update by review only after matching the exact raw Main bytes to reviewed
# engine evidence. This record must not be generated from the checkout.
# Reviewed synthetic merge checkout, ordinary native run attempt 1. All nine
# retained shard archives were SHA-256 checked against GitHub metadata and
# their summaries matched the exact checkout, raw source, run, and attempt.
# The original 12 suites passed 4,395 checks; test_stove_optional passed 56.
# Shard 4: https://github.com/yiyousiow000814/little-leaf/actions/runs/48093135536/artifacts/16183396521
# Shard 4 summary.json SHA-256: bb5ced7219727a1ec51d41fd04c554ecf2b6dc28b6c207a7643096847d5f3035
# Synthetic headless behavior only; no historical pixel, browser, or performance claim.
CURRENT_MAIN_SHA256 = "58e1550a8693dc3407e06ec14af341fa990d8b9c2662d643fe4209e8af2bb108"
ENGINE_TESTED_COMMIT = "56b4cd46c343001ce5dd674b1982b0a801a1e340"
ENGINE_RUN_URL = "https://github.com/yiyousiow000814/little-leaf/actions/runs/48093135536"
