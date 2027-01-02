"""Compare both rail-head centre elevations with the signed cant at every section."""
import csv,json,struct,sys,zlib
from pathlib import Path
import numpy as np
import rails
import rails_mine as mine

def main(D):
    manifest=iter(json.loads((rails.TARGET/'lines.json').read_bytes()))
    totals=[]
    for r in rails.zones(D/'城外/全图'):
        bank=r.n[:,2]*1.44
        ang=np.unwrap(np.arctan2(r.t[:,1],r.t[:,0]))
        curve=(np.interp(r.x+4,r.x,ang)-np.interp(r.x-4,r.x,ang))/8
        level=r.gate|r.station|(~r.ties)|(r.extend!=0)|(abs(curve)<=.00005)
        if not r.main:level[:]=True
        assert not bank[level].any() and not (curve*bank>0).any()
        rate=abs(np.diff(bank)/np.diff(r.x))
        assert rate.max()<=.002001 and max(abs(bank))<=.060001
        count=ends=0
        error=mm=0.
        for start in range(0,len(r.x)-1,288):
            end=min(len(r.x)-1,start+288)
            select=np.unique(np.r_[np.arange(start,end,4),end,start+np.flatnonzero(
                np.diff(r.draw[start:end+1])|np.diff(r.bridge[start:end+1])|np.diff(r.tunnel[start:end+1]))])
            seg=np.stack([select[:-1],select[1:]],axis=1)
            seg=seg[r.draw[seg[:,0]]]
            if not len(seg):continue
            x,y,z,archive,offset,number,size=next(manifest)
            with (rails.TARGET/f'line_{archive:02d}.bin').open('rb') as f:
                f.seek(offset)
                payload=zlib.decompress(f.read(number))
            assert len(payload)==size
            a,b,c,*_=struct.unpack('<6I',payload[:24])
            quads=np.frombuffer(payload,'<f4',a//4,24).reshape(-1,4,3)
            tints=np.frombuffer(payload,'<f4',c//4,24+a+b).reshape(-1,4,4)
            if hasattr(r,'mine_land'):
                assert not r.power and rails.powerline(r)==([],[])
                assert not (r.buffers or r.switches)
                assert np.isfinite(quads).all()
                top=quads[np.all(abs(tints[:,0]-rails.color(mine.RUST))<1.e-6,axis=1)]
                parts=[(0.,mine.BREAKS[0][0]),(mine.BREAKS[0][1],mine.BREAKS[1][0]),
                       (mine.BREAKS[1][1],r.length)]
                for left,right in parts:
                    n=int(np.ceil((right-left)/.5))
                    assert len(top)>=n*2
                    mid=(top[:2*n,[0,1]].astype(float)+top[:2*n,[3,2]])*.5
                    diff=mid[n:]-mid[:n]
                    assert abs(np.linalg.norm(diff[:,:,[0,2]],axis=-1)-mine.GAUGE).max()<.0001
                    mm=max(mm,abs(diff[:,:,1]).max()*1000)
                    line=(mid[n:]+mid[:n])*.5+[x,y,z]
                    expected=r.sample(np.linspace(left,right,n+1))[:,[0,2,1]]
                    assert abs(line[:,0]-expected[:-1]).max()<.0001
                    assert abs(line[:,1]-expected[1:]).max()<.0001
                    count+=n
                    ends+=2*n
                    top=top[2*n:]
                assert not len(top) and mm<.1
                error=mm
                continue
            top=quads[np.all(abs(tints[:,0]-rails.color('b9bcc0'))<1.e-6,axis=1)]
            assert len(top)==len(seg)*2
            # Packed quads run bottom-left, top-left, top-right, bottom-right.
            mid=(top[:,[0,1]].astype(float)+top[:,[3,2]])*.5
            diff=mid[len(seg):]-mid[:len(seg)]
            actual=diff[:,:,1]
            assert abs(np.linalg.norm(diff[:,:,[0,2]],axis=-1)-1.44).max()<.0001
            error=max(error,abs(actual-bank[seg]).max()*1000)
            mm=max(mm,abs(actual).max()*1000)
            count+=len(seg)
            ends+=int(level[seg].sum())
            assert not (abs(actual[level[seg]])>.0001).any()
        assert error<.1
        totals.append([r.index,r.name,int(sum(r.draw)),count,ends,round(mm,4),round(rate.max()*1000,4),round(error,6)])
    assert next(manifest,None) is None
    with (rails.REPORT/'crosslevel.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['编号','线路','采样点','钢轨对段','需水平端点含重复','最大超高毫米','最大变化毫米每米','打包误差毫米'])
        w.writerows(totals)
    print(len(totals),[sum(x[i] for x in totals) for i in range(2,5)], [max(x[i] for x in totals) for i in range(5,8)])

if __name__=='__main__':
    main(Path(sys.argv[1]))
