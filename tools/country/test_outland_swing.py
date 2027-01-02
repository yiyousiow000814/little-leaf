"""Check inward-opening snow gates against registered furniture at 1° intervals."""
import sys,json
from pathlib import Path
import numpy as np
from outland_rooms import source,adapt,Contacts,STORE,register,furnish
from outland import build,mesh,Topo
import outland_hardware


def check(design):
    cat=json.loads((STORE/'catalog.json').read_bytes())
    ct=Contacts(cat)
    plans=source(design)
    for i in [13213,13281,13282,13240,16551,16550,16592]:
        h=plans[i];m=adapt(h)
        mesh.groups.clear()
        topo=Topo.__new__(Topo)
        topo.doors=[]
        build(h,topo)
        outland_hardware.apply(h,topo)
        gate=topo.doors[0]
        widths=m['外观']['门'][0]
        vol=register(m,furnish.items(m)[0],ct)
        distances=[]
        for x,y,side,geometry in gate.parts:
            vertices=np.array([p for faces in geometry.values() for face in faces for p in face[:3]])
            u,z,v=vertices.T
            for a in np.linspace(0,side*np.pi/2,91):
                ix=x+u*np.cos(a)+z*np.sin(a)
                iy=widths['在']+y-z*np.cos(a)+u*np.sin(a)
                for q in vol:
                    gap=np.maximum.reduce((q[0]-ix,q[1]-iy,q[2]-v,ix-q[3],iy-q[4],v-q[5]))
                    distances.append(gap.min())
        print(i,round(min(distances),4) if distances else 'clear')
        assert not distances or min(distances)>0


if __name__=="__main__":
    check(Path(sys.argv[1]))
