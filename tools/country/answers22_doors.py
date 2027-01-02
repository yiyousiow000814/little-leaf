"""Rebuild the two affected #740 4e1b9fef exterior records."""
import json
import subprocess
import tempfile
from pathlib import Path
import numpy as np
from entry_corridor import decode,encode,PLACES,GAME,dw
from crane_flights import trim


def raw(addr):
    with (GAME / addr[0]).open('rb') as f:
        f.seek(addr[1])
        return np.concatenate([np.frombuffer(dw.packet(f),'<f4').reshape(-1,3,n)
                               for n in (3,3,4)],axis=2)


def timber_deck(gate):
    # The design places this cabin above the yard on timber, clear of the
    # original fence. 16 steps supersede the older descriptive text.
    _,x,y,z,a,b=gate[:6]
    mat=np.array([[a,0,b],[0,1,0],[-b,0,a]])
    out=[]
    def timber(l,r,v,w,bottom,top,colour,grade=0.):
        verts=[np.array([i,h+grade*(j-v),-j])@mat+[x,y,z]
               for h in (bottom,top) for i,j in [(l,w),(r,w),(r,v),(l,v)]]
        tint=[int(colour[j:j+2],16)/255 for j in (0,2,4)]
        for indices in [(4,5,6,7),(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            p,q,r,s=[verts[i] for i in indices]
            n=np.cross(r-p,q-p)
            n/=np.linalg.norm(n)
            for tri in [(p,q,r),(p,r,s)]:
                out.append([[*v,*n,*tint,1.] for v in tri])
    for post in (-2.29,0.,2.29):
        for v in (.24,4.76):
            timber(post-.15,post+.15,v-.15,v+.15,-3.42,-.61,'65432c')
        timber(post-.12,post+.12,-.83,5.83,-.61,-.38,'6c4831')
    for v in [-.69,.24,2.5,4.76,5.69]:
        timber(-3.34,3.34,v-.105,v+.105,-.38,-.18,'714a32')
    for i in range(34):
        timber(-3.40,3.40,-.9+i*.2,-.702+i*.2,-.18,-.005,'99693f' if i%5 else '966643')
    for edge in [-3.34,3.34]:
        timber(edge-.045,edge+.045,-.84,5.84,1.015,1.10,'784f33')
        timber(edge-.037,edge+.037,-.84,5.84,.42,.48,'855638')
        for v in np.linspace(-.84,5.84,6):
            timber(edge-.055,edge+.055,v-.055,v+.055,-.005,1.015,'704731')
    for depth,l,r in [(-.84,-3.285,-.6),(-.84,.6,3.285),(5.84,-3.285,3.285)]:
        timber(l,r,depth-.045,depth+.045,1.015,1.1,'784f33')
        timber(l,r,depth-.037,depth+.037,.42,.48,'855638')
        for u in np.linspace(l,r,6 if depth>0 else 3)[1:-1]:
            timber(u-.055,u+.055,depth-.055,depth+.055,-.005,1.015,'704731')
    rise=.1625
    for i in range(16):
        v=-.9-i*.3
        timber(-.55,.55,v-.3,v,-rise*i-.1,-rise*i,'985f36')
    for side in [-.60,.60]:
        timber(side-.065,side+.065,-5.7,-.9,-2.78,-2.6,'67412b',rise/.3)
        timber(side-.05,side+.05,-5.7,-.84,-1.61,-1.525,'794e31',rise/.3)
        for v in np.linspace(-5.64,-.9,5):
            h=(v+.9)*rise/.3
            timber(side-.045,side+.045,v-.045,v+.045,h-.055,h+.99,'794e31')
        timber(side-.08,side+.08,-3.4,-3.25,-3.5,-1.39,'67412b')
    return np.asarray(out,dtype='<f4')


def lookout(gates,ops):
    i=next(i for i,g in enumerate(gates) if g[0]=='2314')
    assert gates[i][2]==91.1
    gates[i][2]=93.7
    for offset in [272014,272225,276378,279439]:
        addr='town/canopy/houses00.bin',offset
        old=raw(addr)
        spans,parts=ops.get(addr,([],[]))
        keep=np.ones(len(old),bool)
        for start,end in zip(spans[::2],spans[1::2]):
            keep[start:end]=False
        # Keep the window, moving door and original roof at the new level.
        # The generic stone plinth and stair are replaced by the timber deck.
        lifted=[]
        for code,d in [(-1,old[keep]),*parts]:
            data=d.copy()
            data[:,:,1]+=2.60
            if offset==276378:
                assert len(data)==301
                data=timber_deck(gates[i])
            lifted.append((code,data))
        ops[addr]=([0,len(old)],lifted)


def bath(gates,ops):
    i=next(i for i,g in enumerate(gates) if g[0]=='16681')
    gate=gates[i]
    assert gate[6]==1.1
    frame=gate.copy()
    gate[1]=23174.50
    gate[6]=2.0
    gate[8]=3
    for offset in [9855569,9860562,9870861]:
        addr='town/onsen/houses00.bin',offset
        old=raw(addr)
        if offset==9855569:
            # Five original noren panels, twenty cm in front of the track.
            old[:,:,0]-=.33
            old[:,:,1]+=.20
            ops[addr]=([0,len(old)],[(-1,old)])
            continue
        # The real timber grids and glass (not the generic threshold
        # infill) split into two pocket sliders under the porch beam.
        if offset==9860562:
            assert len(old)==961
            stock=np.concatenate([old[446:470],old[482:494],old[518:554]])
            fixed=np.concatenate([old[:434],old[554:]])
            # Keep the original centre porch post (18..31). Remove the
            # duplicate generic wall in front of the two open porch bays.
            # Do not clip the centre support or duplicate its head.
            field=np.concatenate([fixed[:18],fixed[32:]])
            cut,more=trim(field,frame,[((-1.74,-.31,.015),(1.74,.32,3.04))])
            wall=np.concatenate([field[~cut],fixed[18:32],np.array(more,dtype='<f4')])
        else:
            assert len(old)==24
            stock=old[12:]
            wall=old[:12]
        left,right=stock.copy(),stock.copy()
        for side,piece in [(-1,left),(1,right)]:
            piece[:,:,2]=6769.5+(piece[:,:,2]-6769.5)*.48-side*.5
            piece[:,:,0]-=.26
        ops[addr]=([0,len(old)],[(-1,wall),(i,np.concatenate([left,right]))])


if __name__=='__main__':
    ledger_path = PLACES/'entries'/'ledger.json'
    ledger = json.loads(ledger_path.read_bytes())
    for key,correct in [('canopy',lookout),('onsen',bath)]:
        path=PLACES/'entries'/f'{key}.bin'
        base=subprocess.check_output(['git','show','c1997c8f4:'+path.relative_to(GAME.parent).as_posix()],cwd=GAME.parent)
        with tempfile.TemporaryDirectory() as temporary:
            source=Path(temporary)/path.name
            source.write_bytes(base)
            gates,ops=decode(source,True)
        assert encode(gates,ops)==base
        correct(gates,ops)
        data = encode(gates,ops)
        row, = [r for r in ledger if r[0] == key]
        assert len(gates) == row[1]
        path.write_bytes(data)
        row[3] = len(data)
    ledger_path.write_bytes((json.dumps(ledger, indent=1)+'\n').encode())
