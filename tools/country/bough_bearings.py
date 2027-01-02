"""Read the baked solids back, checking the 40 suspended floors at every bearing."""
from pathlib import Path
import csv
import struct
import zlib
import numpy as np
import shapely as sh
from bough_supports import REPORT, BASE, Timber, UP, source, frame


def supports():
    parts=[]
    with (BASE/'game/terrain/elder/supports.bin').open('rb') as fp:
        while head:=fp.read(44):
            nv,ns,ni,raw,size=struct.unpack('<6f5I',head)[6:]
            block=zlib.decompress(fp.read(size))
            assert len(block)==raw
            points=np.frombuffer(block,'<f4',count=3*nv).reshape(-1,3)[:,[0,2,1]]
            idx=np.frombuffer(block,'<i4',count=ns,offset=nv*28).reshape(-1,3)
            parts.append(points[idx])
    model=Timber.__new__(Timber)
    model.faces=np.concatenate(parts).astype(float)
    model.tree=sh.STRtree(sh.box(*model.faces.min(1)[:,:2].T,*model.faces.max(1)[:,:2].T))
    return model


def main():
    mesh=supports()
    audit=[]
    for group in ['公共屋子','店','住家']:
        for h in source('屋子/房子/'+group+'.json'):
            if h['凹处']!='枝下面':continue
            transform=frame(h)
            data=h['外观']['托']
            for j,((a,b),r) in enumerate(zip(data['小梁'],data['小梁粗']),1):
                line=sh.LineString([a[:2],b[:2]])
                for i,m in enumerate(data['大梁'],1):
                    chord=sh.LineString([m['从'][:2],m['到'][:2]])
                    if not line.crosses(chord):continue
                    p=transform([*line.intersection(chord).coords[0],a[2]-r])
                    hits=mesh.trace(p+UP,-UP,2.)
                    nearby=hits[abs(hits-1.)<.003]
                    audit.append([h['编号'],j,i,*np.round(p,5),len(nearby),
                                  round(float(max(abs(nearby-1.))*1000),4) if len(nearby) else ''])
    with (REPORT/'seats.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['home','joist','beam','east','north','elevation','faces_within_3mm','max_offset_mm'])
        out.writerows(audit)
    print('Bearings',len(audit),'with less than two surfaces',sum(row[-2]<2 for row in audit))
    assert len(audit)==1058 and all(row[-2]>=2 for row in audit)


if __name__=='__main__':
    main()
