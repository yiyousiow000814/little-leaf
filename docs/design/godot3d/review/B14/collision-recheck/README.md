# B14: stream collision retest (QA only)

Candidate remains exactly eccb44943a33254a3e881305d3fc91a201c71ae7. No production file changes. The earlier tests in dc36c7c056ec disabled world processing and did not drive Footpath.move, which is responsible for the 0.3 s collider refresh. The new script explicitly waits for the actual streamed positive cells and drives native Footpath.move; it does not manually call refresh or add blocking shapes. Check original and candidate separately in the full game with Godot 4.6.3, holding camera/settings fixed.

```sh
GODOT --path game --windowed --resolution 1280x720 --disable-vsync --script PATH/b14_collision_recheck_full.gd -- original
GODOT --path game --windowed --resolution 1280x720 --disable-vsync --script PATH/b14_collision_recheck_full.gd -- candidate [candidate-resource-pack.zip]
```

The isolated collision check used the exact current footpath.gd, old/candidate data, actual source cells 11208/11209/11499 and no fabricated plane or collider. With no collider registration both modes reproduced empty rays; normal Footpath.move registered the delayed props cell after 0.35 seconds. The candidate stopped all 12 center routes on cell 11499 layer 8, passed all 24 perimeter routes, and hit all three table-top rays, without terrain fallback. The original allows all 12 center paths and passes all 24 perimeter paths; its three rays hit the original floor/markings. Normal movement was stopped by the real collider and leaving released all attached bodies. See isolated-collision.log. This isolated check is not full-world or GPU acceptance. The full script parsed with Godot 4.8; independently run in the full production game on 4.6.3. Candidate must still pass before any production integration.
