# Street coaches and Willow shelter

Open Coaches.blend in Blender 4.5.9 LTS to inspect the four numbered buses.
The rear body extension adds 5% of each original overall length behind the rear axle. The front, axles, door positions and pose origin stay fixed. The game uses separate front and rear bounds.

The pavement side has a front entrance and a mid-body exit. Willow.blend
provides only the shelter, layers 02 and 03. Run in a scratch directory.

```sh
blender -b Coaches.blend -t 10 --python-exit-code 1 -P bake.py
blender -b Willow.blend -t 10 --python-exit-code 1 -P bake.py
```

Run the [border workflow](../../README.md#baked-sprite-borders) before import.
Keep the existing import settings and refresh the hashes under
game/assets/exterior/bus_stop_c. Coach frames are 360 × 336 at 4× density
with ground pivot (180, 240). Only update shelter cache keys when rebaking
the shelter.

For steering, copy steering.py into the scratch directory. Use a fresh
poses/ folder for each model revision. Run:

~~~sh
blender -b Coaches.blend -t 10 --python-exit-code 1 -P steering.py
godot --headless --path game --script /path/to/pack_coaches.gd -- /path/to/poses
~~~

Render one route at a time around the straight pose's origin with the
original scene lighting. Sharing a plate casts shadows between coaches
that disappear on the switch to straight travel. The packer expects
one <route>_<side>_<pose>.png per exposure (all indices zero-based).

The front wheels steer independently. The rear axle follows the street
curve and stays square to the chassis. Each direction has 15 strips of six
poses (2880 × 384), totalling 90 complete 480 × 384 exposures, pivot
(245, 268), 1.2× density. Distances run from the berth to the lane along
the street axis, measured at the rear axle. The arrival spans 22 tiles
and departure spans 16. Copy poses/coach_path.gd to game/scripts/rendering
whenever rebuilding the poses. It supplies matching distances, lateral
offsets, headings and front wheel angles to coach_turn.gd.
Copy the numbered In/Out PNGs to
bus_stop_c, pad cells with the same border workflow, enable mipmaps and
refresh PROVENANCE.json. The renderer uses only the current strip and one neighbour
and blends coverage between neighbouring views. Straight and stopped
poses retain the 4× exposure. Verify both door positions and the entire
turn with test_bus_stop.gd and test_parking_render.gd.

The 23.2-tile shelter has four oak benches and eight rear glass panels. The
three 992 × 656 layers at 3× density share pivot (496, 386). Draw at 0.8
local scale before applying SHELTER_SCALE and keep the curb corridor free. The roundel is fixed to the existing approach-side canopy post. There is no separate pole or ground socket.
The two marked berths are 12 tiles apart. All buses enter at the rear
and leave at the front. The lead bus straightens at the rear mark, then
rolls to the front one. The first visit and every third visit after it
include a second coach, which docks 1.4 seconds later. Every other paired
visit includes a third coach waiting just outside the rear marking at
the same spacing. Once the rear coach starts moving, the third follows
and the cars behind it restart in sequence. Through traffic can pass
once the turning coach’s rear corner clears the lane by 0.2 tiles.
Riders only board at a berth. Check both queues, the last bumper and the parking
exit with test_bus_stop.gd.

The design is awaiting visual review. The previous shelter remains in
revision 9114e80a.
