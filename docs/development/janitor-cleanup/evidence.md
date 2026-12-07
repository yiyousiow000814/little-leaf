# Desktop janitor sweep closeout

Issue #307: fresh cleanup still played a throw animation after a sweep, despite removing the requirement for a bin.

On desktop, guest-floor debris and independent litter now settle at the existing sweep contact. A spill still needs mopping. A legacy save already in the disposal stage finishes that stage once, using existing save fields and validation. Manual cleanup, economy, bin ownership and non-desktop behavior are unchanged.

## Verification

- Godot 4.6.3 direct service regression: 43 checks. Exactly the two new throw-stage assertions fail against the unchanged engine code, and all checks pass on the fix.
- Synthetic 0.05-second steps show 18 disposal steps removed in both fresh paths. This removes 0.90 seconds of gameplay animation, not render or CPU time.
- The existing regression reloads a legacy disposal at 0.70 seconds and verifies one completion. It also checks manual cleanup idempotence and optional bin purchase/save behavior.
- Native framebuffer review is separate from the logic gate. No user profile or online services are needed.

[Workflow diagram](janitor-cleanup.mmd) · [Comparison workbook](janitor-cleanup.xlsx)
