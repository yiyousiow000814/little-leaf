# Willow Road

Open WillowRoad.blend to inspect the roadway, footpaths, storm drains and optional parking insert. Collections 01–03 share a camera. Enable collection 04 alone for the driveway. Blender X and negative Y are game X and Z. The height axis is in tiles. Paving joints stay on a straight grid. Only cut slabs at the perimeter, edging and drains follow the curves.

To rebuild the model and all four renders, copy stone.py to an empty directory and run Blender 4.5.9 with the following arguments. The output directory is the directory containing the script. The generator rebuilds the scene from scratch. Save any manual edits separately.

~~~sh
blender -b -t 10 --python-exit-code 1 -P /path/to/stone.py
~~~

Run the [edge padding workflow](../../../README.md#baked-sprite-borders) before importing the PNGs. Update the digest of each padded PNG and the blend file in the accompanying PROVENANCE.json.

Willow covers world Z from −24 to 6 and Approach continues to 36. Lane repeats every 12 tiles outside that section. Driveway covers the entrance and bays only when parking is owned. The four matching orthographic cameras reduce unused transparent pixels by aligning their long edges with the street. The game samples the camera planes through willow_road.gd.

The stop sits opposite the starter café, with its canopy centred at Z = 4.5. The two marked berths have centres at −1.5 and 10.5. The straight curb runs for 28 tiles from −11.1 to 16.9. Behind the second bumper the curb tapers back to the regular street by 35.4. This taper follows the turning envelope of the rear wheels and overhang. At the front the exit spans 10 tiles, ending at −21.1. Match both curves to cafe_camera_landmarks.gd.

The boarding surface stays flush from −5.92 to 11.38. The curb moves 3.61 tiles outward at the stop. The outer sidewalk flares ahead of the curb so pedestrians can continue past the stop. Keep the shelter badge on the canopy post and the boarding area clear. A shallow dark gutter runs past both berths.

Run test_environment_scope.gd for the shared joints, UV limits and parking ownership. Inspect the turning pocket and both joins at normal and detail zoom. Check the front and middle doors stay clear of the iron grates.
