"""Current Main headless qualification, separate from all frozen captures."""

# Update by review only after matching the exact raw Main bytes to reviewed
# engine evidence. This record must not be generated from the checkout.
# PR428, attempt 1: Godot 4.6.3 Mail claim/render/UI
# passed 17/75/118 checks; Storage UI and Intro passed 685/1672 checks.
# These are headless behavior checks, not historical pixel evidence.
CURRENT_MAIN_SHA256 = "da47fd43bae616e087c44ac899babc4344408952144372dd4c57c588c0b433ba"
ENGINE_TESTED_COMMIT = "7194d9559535ddd4cc94f65ec28c88ebb41674db"
ENGINE_RUN_URL = "https://github.com/yiyousiow000814/little-leaf/actions/runs/47964259022"
