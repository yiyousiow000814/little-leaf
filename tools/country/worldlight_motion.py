"""Measure a brightness reversal of at least 6/255 between adjacent frames."""
import csv
from pathlib import Path
import sys
import numpy as np


def measure(path):
    table = []
    for f in sorted(path.glob('*.gray')):
        key, case = f.stem.split('-')
        a = np.fromfile(f,np.uint8).reshape(13,500,800).astype(np.int16)
        for area,zone in [('full',a),
                          ('wall',a[:,20:450,50:430] if key.startswith('star') else
                                  a[:,47:415,56:170] if key.startswith('mill') else None)]:
            if zone is None:
                continue
            delta = np.diff(zone,axis=0)
            flips = np.sign(delta[:-1]) != np.sign(delta[1:])
            amp = np.minimum(np.abs(delta[:-1]),np.abs(delta[1:]))
            table.append([key,case,area,amp.size]+[int(np.sum(flips & (amp>=n))) for n in (6,20,40)])
    with (path/'motion.csv').open('w',newline='',encoding='utf-8') as output:
        writer = csv.writer(output,lineterminator='\n')
        writer.writerow(['site','mode','region','observations','reversed_6','reversed_20','reversed_40'])
        writer.writerows(table)


if __name__=='__main__':
    measure(Path(sys.argv[1]))
