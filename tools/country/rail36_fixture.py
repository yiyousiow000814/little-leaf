"""Tiny geometry oracle. No scene data or window is needed."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
import csv
import numpy as np
from rail36_archive import emit
from rail36_envelope import poses


def check(exe):
    # At the centre of a circular arc the inward offset must have the
    # prescribed sign and magnitude whichever way we traverse the line.
    theta=np.linspace(-.5,.5,501)
    for sign in (-1.,1.):
        arc=np.column_stack([100*np.cos(theta),np.zeros(len(theta)),100*np.sin(theta)*sign])
        test=poses(arc,.5)
        centre=test[len(test)//2]
        assert abs(abs(centre[1])-.245)<.0001 and abs(centre[2]-99.755)<.0001
    # A centre-through triangle must register even when all three vertices
    # and every edge of the original triangle lie outside the box.
    cases=[
        ("span", [[-20,2,-25],[20,2,-25],[0,2,25]]),
        ("inside", [[1.799,0,0],[1.799,0,1],[1.799,1,0]]),
        ("side", [[1.801,0,0],[1.801,0,1],[1.801,1,0]]),
        ("floor", [[0,-.1,0],[0,-.1,1],[1,-.1,0]]),
        ("raised", [[0,4.599,0],[0,4.599,1],[1,4.599,0]]),
        ("above", [[0,4.601,0],[0,4.601,1],[1,4.601,0]]),
        ("end", [[0,2,9.801],[1,2,9.801],[0,3,9.801]]),
        # A non-overlapping diagonal with an overlapping AABB.
        ("miss", [[1.,6.,9.79],[3.,4.,9.79],[3.,4.,11.79]])
    ]
    with TemporaryDirectory() as folder:
        tmp=Path(folder)
        np.array([0,0,0,0,0,0,1,0,0,0,1,0,0,0,1],'<f8').tofile(tmp/'poses.bin')
        with (tmp/'objects.bin').open('wb') as f:
            for name, v in cases:emit(f,name,v)
        subprocess.run([exe,folder],check=True)
        with (tmp/'contacts.tsv').open() as fp:
            rows=list(csv.DictReader(fp,delimiter='\t'))
        assert [r['mesh'] for r in rows]==['span','inside','raised']
        assert rows[-1]['band']=='2'
        subprocess.run([exe,folder,"--overhead"],check=True)
        with (tmp/'overhead.tsv').open() as fp:
            rows=list(csv.DictReader(fp,delimiter='\t'))
        assert {r['mesh'] for r in rows}=={'above','miss'}


if __name__=='__main__':
    check(sys.argv[1])
