# Shell Island vehicles

The original Blender file in source/Blossom.blend is from Cars569 / Canopy / Boulevard, SHA-256 f60a1dac0e2c9f6b4f8a07568524d940ba41fd1adb583da834e76a06699ac952. Never use IslandCars.blend as a build input. It is the editable metric output. The file has 55 collections with individual editable parts, no actors. The 3D scene uses static vehicles only. The four coaches are outside this set.

From the project root, using Blender 4.5.9 and Godot 4.6.3, set CAFE_OUT to the review folder and SOURCE740 to the world_data.tar.xz archive from a5cb0c6c09def34aa84ade4296ac160497c56b83. Use the project Python environment containing numpy, scipy, shapely and PyMuPDF. The current report uses the local Microsoft YaHei font.

    blender -b --factory-startup --disable-autoexec tools/shell/source/Blossom.blend --python-exit-code 1 -P tools/shell/fleet_blender.py
    python tools/shell/shops.py
    python tools/shell/island.py "$env:SOURCE740"
    python tools/shell/markings.py
    python tools/shell/sun.py
    ./tools/shell/report.ps1 -Godot $god -Folder $env:CAFE_OUT

Run the shell/island.tscn scene with --check and --crossings separately after the -- delimiter. Review the resulting frames, especially any changes in the authored survey order or the manually chosen sight lines in atlas_report.py. Use a fresh review directory for a new map revision. Dimensions in the report refer to design envelopes, not to a measured live actor or to animated suspension. Tyre contact is measured against the terrain plus each driveway top. Hull tests cover other parked cars and building footprints, not every plant or piece of street furniture.
