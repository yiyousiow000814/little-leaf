# Fixed dirty-save interval

Game progress uses one five-second automatic schedule on native, ordinary Web and CrazyGames. Successful model changes, manual cleanup and advancing simulation mark progress dirty. Those events do not open a save or reset the clock. A clean slot does nothing; a busy writer, blocked authority or active drag retains dirty work for the next slot. Long frames submit at most one write.

Manual Save, Apply decorating, window close, diagnostic capture and the existing browser lifecycle flush remain immediate requests. Web uses its existing single pending write and coalesced explicit requests. Hide/page termination is still not a synchronous IndexedDB durability promise. CrazyGames SDK acceptance remains distinct from remote cloud confirmation.

Each accepted receipt marks only its submitted generation clean. Newer changes remain dirty and unsaved until a later receipt. Failed writes retain the existing error and dirty state for a five-second retry; account, profile, revision, ownership and recovery blockers are unchanged. Native writes retain the existing validation, temporary-file flush and atomic rename.

The composed Decorate transaction uses active-session saves to serialize its baseline, X to discard the complete draft, and Apply to end the session before its immediate request. Confirmed external credits update both the live wallet and cancel baseline exactly once. Model event subscriptions remain owned by the live model across same-model and replacement startup retries.

The composed writer includes the separately reviewed three-line last-good containment: before opening its temporary file, it applies the existing active-customer reader access predicate. Refusal preserves the previous primary and temporary bytes. It does not relax physical placement or the reader, and does not settle the separate optional-service access policy. The fixed interval is implemented in the [autosave policy](../../game/scripts/persistence/cafe_autosave_policy.gd) and exercised by the [scheduler fixture](../../tests/persistence/test_crazygames_autosave.gd). For current integration and player-facing acceptance, use the [roadmap](../roadmap.md#current-state); source and test coverage alone do not establish either.

Focused fixtures retain the existing policy marker and exercise both backends, fixed slots, coalescing, blocked/failed attempts and ordinary Web acknowledgements. Synthetic Source checks do not replace actual Godot or browser qualification. Player-original profiles and production services are outside the preparation scope.
