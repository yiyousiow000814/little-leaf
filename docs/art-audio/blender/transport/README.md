# Willow shuttle and shelter · #522

Open Willow.blend in Blender 4.5.9 LTS. Collection 01 is the coach.
Hide it and show 02 and 03 together for the shelter. Toggle Calibration
to inspect the one-tile grid. Positive X and negative Y follow the two
ground axes. The rear door faces the pavement on the far side of the coach.

In a scratch copy of this directory, run the following command.

```sh
blender -b Willow.blend -t 10 --python-exit-code 1 -P bake.py
```

Run the [border workflow](../../README.md#baked-sprite-borders) on each output
before preview or import. Preserve the existing import settings. Copy the four
padded PNGs into game/assets/exterior/bus_stop_c and update PROVENANCE.json
and both shelter cache keys. Regenerate the atlas receipt after source changes.
OptiX replays can vary slightly in RGB. The checked-in PNGs are the runtime
inputs. Reopening this source and rendering all four layers again on the
original machine produced identical alpha and RGBA PSNR above 92 dB.

The runtime projects the coach bake onto its roof, long side and rear during
the shallow pull-in. This works for the current camera and heading interval
only. A reverse route would expose the other side and need its own views.
The shelter uses a common composition, with the waiting area between the
bench and canopy. The flag is at the approach end, away from the rear door.
The design is awaiting visual review. The previous shelter remains in
revision 9114e80a.
