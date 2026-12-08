"""Current Main headless qualification, separate from all frozen captures."""

# Update by review only after matching the exact raw Main bytes to reviewed
# engine evidence. This record must not be generated from the checkout.
# Idle fallback checkout-claim reuse, isolated first-party native QA push, attempt 1.
# Godot 4.6.3 Mail claim/render/UI passed 17/75/118 checks; Storage UI/Intro
# passed 685/1672 checks. All 12 native suites passed 4,395 checks total.
# Headless synthetic behavior only, not historical pixel evidence.
# Exact printed engine summary SHA-256:
# 5376de7594545c2b9d7332d826aa659f37bbadf53b4418681009be3e0e8656e0
CURRENT_MAIN_SHA256 = "b793c1cc499ae239c81db1ab5c263e9fb1b371c4de6c623b0decd2c943fc1815"
ENGINE_TESTED_COMMIT = "af30665dc9548bbaf264eabb86929fe9a0cc3aee"
ENGINE_RUN_URL = "https://github.com/yiyousiow000814/little-leaf/actions/runs/48027432106"
