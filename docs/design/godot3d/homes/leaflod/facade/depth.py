"""Orthographic visibility and depth comparison in shop-local coordinates."""
from pathlib import Path
import csv
import os
import numpy as np

def raster(points, faces, angle, density=40):
    # 25 mm per sample. Sufficient guard band for the 11.5 x 14.4 m fronts.
    theta = np.deg2rad(angle)
    c,s = np.cos(theta),np.sin(theta)
    xy = (points @ [[c,0],[0,1],[-s,0]] + [7.,1.6])*density
    z = points @ [s,0,c]
    width = 14*density
    depth = np.full(width*(17*density),-100.)
    for k in range(0,len(faces),4096):
        tri = faces[k:k+4096]
        boxes = xy[tri]
        low = np.ceil(boxes.min(1)-.5).astype(int)
        high = np.floor(boxes.max(1)-.5).astype(int)
        dx,dy = (high-low+1).T
        cells = dx*dy
        idx = np.repeat(np.arange(len(tri)),cells)
        offset = np.arange(len(idx))-(cells.cumsum()-cells)[idx]
        x = low[idx,0]+offset%dx[idx]
        y = low[idx,1]+offset//dx[idx]
        a,b,c0 = boxes.transpose(1,2,0)
        u,v = b-a,c0-a
        det = (u[0]*v[1]-u[1]*v[0])[idx]
        hx,hy = x+.5-a[0,idx],y+.5-a[1,idx]
        with np.errstate(divide='ignore', invalid='ignore'):
            r = (v[1,idx]*hx-v[0,idx]*hy)/det
            t = (u[0,idx]*hy-u[1,idx]*hx)/det
            ok = (r>=0)&(t>=0)&(r+t<=1.)
        i = idx[ok]
        a,b,d = z[tri].T
        val = a[i]+(b-a)[i]*r[ok]+(d-a)[i]*t[ok]
        np.maximum.at(depth,x[ok]+y[ok]*width,val)
    return depth

def main():
    here = Path(__file__).resolve().parent
    rows = []
    for path in sorted(Path(os.environ["FACADE_OUT"]).glob('17???.npz')):
        m = np.load(path)
        for degrees in (0,-60,60):
            a = raster(m['p'],m['t'],degrees)
            b = raster(m['q'],m['f'],degrees)
            both = (a>-100)&(b>-100)
            miss = np.count_nonzero((a>-100)^(b>-100))
            delta = abs(a[both]-b[both])*1000.
            rows.append([path.stem,degrees,len(delta),miss,round(100*miss/(len(delta)+miss),4),
                        *(round(float(v),3) for v in np.percentile(delta,[50,95,99,100])),
                        np.count_nonzero(delta>100)])
        print(rows[-1],flush=True)
    with (here/'depth.csv').open('w',encoding='utf-8',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['shop','degrees','both','xor','xor_percent','median_mm','p95_mm','p99_mm','max_mm','over_100mm'])
        out.writerows(rows)

if __name__=='__main__':
    main()
