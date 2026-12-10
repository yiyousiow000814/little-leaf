"""Current Main headless qualification, separate from all frozen captures."""

# Update by review only after matching the exact raw Main bytes to reviewed
# engine evidence. This record must not be generated from the checkout.
# #507 Staff work contacts, ordinary PR attempt 1, exact synthetic merge.
# Godot 4.6.3: all 9 native engine jobs passed 161 canonical suites.
# Verified all 9 archive sizes, SHA-256 hashes, attempt and identical source maps.
# The work-claim suite passed 195 assertions, including late checkout admission.
# Merged engine summary SHA-256:
# 7c3cb801ab924eb9a3bde40171bf54c31b444f59bbeebfae0be1eb2a7d49b813
# Headless synthetic behavior only, separate from Web and rendered comparisons.
CURRENT_MAIN_SHA256 = "2a1b36f1273a5f1c2746cee60425592b1019fdd7d46df92aed3a79b68a37fa95"
ENGINE_TESTED_COMMIT = "5e3891e2ec21dd87b2700227d9daf5301b23c2dc"
ENGINE_RUN_URL = "https://github.com/yiyousiow000814/little-leaf/actions/runs/48568842779"
