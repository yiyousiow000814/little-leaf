"""Extract real approach surfaces for doorway_walk.gd (excludes regional streams)."""
from pathlib import Path
import sys
import json
import math
import struct
import numpy as np
from outland import houses,openings,TARGET
from cape import unpack,read

def gates(root):
    result=[]
    # Use the same selection as the connected game. Duplicates belong
    # to the regional tests and no longer receive an outland apron.
    line=next(s for s in (TARGET/'main.gd').read_text().splitlines() if s.startswith('const REGIONAL :='))
    regional=json.loads(line.split(':=')[1])
    for k,h in houses(root).items():
        if str(k) in regional:continue
        p=h['位置']
        x,y=p['门面正中']
        c,s=p['往右']
        for it,z,_ in openings(h):
            if not it.get('大门') or z>.1:
                continue
            a,b=it['中'],it['在']
            side=it['面']
            if side in 'EW':
                a,b=b,a
            theta=math.atan2(s,c)-{'S':0,'N':math.pi,'E':math.pi/2,'W':-math.pi/2}[side]
            result.append([str(k),x+a*c+b*s,z+p['一楼地板海拔'],y+a*s-b*c,
                           math.cos(theta),math.sin(theta),it['宽'],it['高']])
    return result

def main(root,qa):
    rows=gates(root)
    qa.mkdir(exist_ok=True)
    with (qa/'outland.geo').open('wb') as out:
        data=json.dumps([rows,[]]).encode()
        out.write(struct.pack('<I',len(data))+data)
        for layer,name,bank in [(0,'index','shells'),(1,'ground','ground')]:
            regions=read(TARGET/(name+'.json'))['streams']
            with (TARGET/(bank+'.bin')).open('rb') as fp:
                for key,(offset,parts,box) in regions.items():
                    local=[(x,y,z)for k,x,y,z,*_ in rows if k==key]
                    if not local:continue
                    fp.seek(offset)
                    for group in parts:
                        vs=unpack(fp).reshape(-1,3,3)
                        unpack(fp)
                        unpack(fp)
                        low,high=vs.min(1),vs.max(1)
                        use=np.zeros(len(low),bool)
                        for center in local:
                            use |= ((low < np.add(center,[4,3,4])) & (high > np.subtract(center,[4,3,4]))).all(1)
                        if use.any():
                            raw=vs[use].tobytes()
                            out.write(struct.pack('<II',layer,len(raw))+raw)
    print(len(rows),'entrances',len(set(p[0] for p in rows)),'buildings')

if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
