"""South Cape foundation work on the connected terrain, after surface.py."""
import csv,json,struct,sys,zlib
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from cape import Topo,rows,BASE,unpack

def adjust(D):
    topo=Topo(D)
    plans=list(rows(topo))
    assert len(plans)==92
    with (BASE/'atlas/full.bin').open('rb') as f:
        dem=unpack(f).reshape(2934,4668)
    report=Path('docs/design/godot3d/homes/cape')
    report.mkdir(parents=True,exist_ok=True)
    for j in [14,15]:
        p=BASE/f'atlas/5_{j}.bin'
        with p.open('rb') as f:
            diff=unpack(f).reshape(769,769).copy()
            tail=f.read()
        x0,y0=3843,768*j+3
        y,x=np.mgrid[y0:y0+769,x0:x0+769]
        base=map_coordinates(dem,[(y-3)/6,(x-3)/6],order=1)
        land=base+diff
        weight=np.zeros_like(base)
        target=np.full_like(base,1e5)
        limit=target.copy()
        for kind,h in plans:
            pose=h['位置']
            ox,oy=pose['门面正中']
            if not y0-55<=oy<=y0+823:continue
            z=pose['一楼地板海拔']-.115
            boxes=[b['范围'] for b in h.get('体量',[]) if b['底']<.5]
            boxes+=[b['范围'] for b in h.get('旁边的块',[])]
            if kind=='home':boxes.append([-h['宽']*.5,0,h['宽']*.5,h['深']])
            assert boxes
            area=np.s_[max(0,int(oy)-y0-55):int(oy)-y0+56,int(ox)-x0-55:int(ox)-x0+56]
            dx,dy=x[area]-ox,y[area]-oy
            u,v=[dx*pose[n][0]+dy*pose[n][1] for n in ('往右','往屋里')]
            for a,b,c,d in boxes:
                q=np.hypot(np.maximum(np.maximum(a-u,u-c),0.),np.maximum(np.maximum(b-v,v-d),0.))
                near=(q<=1.39)
                limit[area][near]=np.minimum(limit[area][near],z)
                k=np.clip((3.3-q)/2.1,0,1)
                k=k*k*(3.-2.*k)
                # Keep the original flight to the road clear, even on the uphill side.
                if pose.get('门前台阶',0):
                    k*=np.clip((v+.25)/1.3,0,1)
                else:
                    # A level threshold. Do not raise the neighbouring roadbed.
                    k*=np.clip((v+2.2)/1.1,0,1)
                replace=(k>weight[area])|((k==weight[area])&(z<target[area]))
                target[area][replace]=z
                weight[area][replace]=k[replace]
        changed=np.minimum(land+(target-land)*weight,limit)
        delta=np.rint((changed-base)*100).astype('<f4')*.01
        print('page',j,'changed',int((abs(diff-delta)>.005).sum()),'range',float((delta-diff).min()),float((delta-diff).max()))
        b=delta.tobytes()
        packet=zlib.compress(b,3)
        p.write_bytes(struct.pack('<II',len(b),len(packet))+packet+tail)
    final=Topo(D)
    with (report/'levels.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['编号','东','南','一楼','原地面','修整后地面','门前台阶'])
        for kind,h in plans:
            pose=h['位置']
            x,y=pose['门面正中']
            writer.writerow([h['编号'],x,y,pose['一楼地板海拔'],round(topo.ground(x,y),3),round(final.ground(x,y),3),pose.get('门前台阶',0)])
if __name__=='__main__':adjust(Path(sys.argv[1]))
