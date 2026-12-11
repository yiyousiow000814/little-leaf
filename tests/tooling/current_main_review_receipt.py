"""Current Main headless qualification, separate from all frozen captures."""

# Update by review only after matching the exact raw Main bytes to reviewed
# engine evidence. This record must not be generated from the checkout.
# PR #512 covered stove pickup. Verified the eight successful ordinary CI
# shard archives against their exact synthetic merge and published digests.
# Shard 4 reached a workface fixture that assumed a starter counter.
# With an explicitly purchased counter, that suite and the three remaining
# suites passed locally against the same Main bytes.
# Local continuation summary SHA-256:
# 8be147e88380e4c9e600208f553aa2d7e9d43a3fe639a0dddb3eb171c9627b9d
CURRENT_MAIN_SHA256 = "d5193f4836569ed0366fccdb14398057abf7db91f4ac25e66f56122b4ed87ec2"
ENGINE_TESTED_COMMIT = "2e519dd12618fee06e2fec45192974ee24fbdec3"
ENGINE_RUN_URL = "https://github.com/yiyousiow000814/little-leaf/actions/runs/48735004584"
