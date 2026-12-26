# World map generator

Draws the zoomable map of the Little Leaf world and writes the data that later scenes can be built from. It is design tooling: nothing here is loaded by the game, and no build or release step runs it. The setting itself is described in [docs/design/world](../../docs/design/world/README.md).

## What is here

- `generator/`: Python and Node programs that make the world
- `valley/`: the parts `mkvalley3.py` joins into `site/valley.js`, the drawing of 忘归谷. Its painted ground comes from `generator/valleyfloor.py`
- `site/`: source of the map page (canvas, no framework). The generated page data is not tracked
- `data/world_data.tar.xz`: the finished world as GeoJSON and JSON, plus 16-bit height images. Units are metres, 1 cell = 1 m, origin top left, sheet 28008 x 17604
- `data/paving.json`: ground materials, colours and street furniture of every region; the map is drawn from the same table
- `data/people.json`, `data/homes.json`: 310 characters and the house each one lives in

Unpack the data with `tar -xJf tools/world_map/data/world_data.tar.xz -C <folder>`. `高度和分层说明.md` inside explains the files, sizes and levels.

## Rebuild

The programs expect to run from `/tmp/h` with the page in `/tmp/h/site`, and need Python 3 (numpy, scipy, shapely, numba, Pillow, scikit-image) and Node with Playwright.

1. `python3 nterr.py`, then `SNAP=1 python3 -u build.py`: coast, rivers, towns, railways (about 9 minutes). This step starts from two older terrain files (`land0.npz`, 290 MB, and `water0.pkl`) that are not in the repository, so a rebuild from nothing is not possible from this folder alone
2. `bash fin2.sh`: road surface, crossings, car parks, checks, page data, game data, underground plan (about 12 minutes)
3. `python3 sshow.py` lists every road join that failed the check. `python3 sheets.py` makes picture sheets of random joins for looking at

`patches.sh` runs the latest steps (`list51.py` to `list77.py`) on the finished world: car parks, kerb bays, one-way streets, staggered bus stops and single places. `kerbplan.py` decides which street may have bays, `list62.py` moves the centre line. The rules are in [curb parking](../../docs/design/world/curb-parking.md).

`joints.py` runs the later steps in order. `seam.py` holds the checks: joins between roads, paths, yards, bridges and ditches, and nothing private under a road.
