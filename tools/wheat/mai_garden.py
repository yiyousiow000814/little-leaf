"""Build only the three released 11082 runs. Run from the repository root."""
from pathlib import Path
from random import Random
import sys

sys.path[:0]=[str(Path('tools')/part) for part in ('wheat','town','shell')]
from fences import stone_run
from mesh import write_geometry


def build():
    # #740 cc880bbff, 麦丘村/地图/线状物.geojson. Tie in to the last
    # untouched western bay and stop at the retained upper garden.
    line=[(7291.42,8537.77,64.05),(7299.73,8538.06,64.05),
          (7303.80,8532.96,65.78),(7302.79,8530.54,65.78)]
    stone_run(line,[63.31,63.31,64.05],1.,.135,Random(11082),dressed=True)
    with Path('game/terrain/places/mai_garden.bin').open('wb') as fp:
        write_geometry(fp,{})


if __name__=='__main__':
    build()
