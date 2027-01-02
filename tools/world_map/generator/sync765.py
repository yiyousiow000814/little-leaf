# sync765.py : what the 3D world (PR 765) found out about heights goes back into the files: floors level with the street at the door, the hanging bridge of 红岩村
import json,os
_D=os.path.dirname(os.path.abspath(__file__))+'/'
def floors(rows):
    n=0
    for k,(a,b) in json.load(open(_D+'floors765.json'))['房子'].items():
        r=rows[int(k)]
        if abs(r[1]-a)<.11 and a!=b: r[1]=b;r[5]=round(b+r[4],1);n+=1
    return n
def bridge(roads):                                # three paths meet at the two heads of the bridge; the deck hangs a little
    n=0
    for r in roads:
        l=r['线形']
        for i,p in enumerate(l):
            if abs(p[0]-15168.4)<.3 and abs(p[1]-6809.4)<.3 or abs(p[0]-15169.4)<.3 and abs(p[1]-6742.2)<.3: p[2]=189.7;n+=1
            elif r['分段'] and any(s['位置']=='桥上' for s in r['分段']) and abs(p[0]-15169)<1 and 6742.5<p[1]<6809: t=(p[1]-6742.2)/67.2;p[2]=round(189.7-4*1.2*t*(1-t),1);n+=1
    return n
if __name__=='__main__':
    O=_D+'gamedata/'
    import sys;sys.path.insert(0,_D);from oneroof import oneroof
    f=O+'房子高度.json';D=json.load(open(f));print('floors',floors(D['房子']));oneroof(D['房子'],_D+'plan_旧城区_大小高低.json');json.dump(D,open(f,'w'),ensure_ascii=False,separators=(',',':'))
    f=O+'道路高度.json';D=json.load(open(f));print('bridge',bridge(D['道路']));json.dump(D,open(f,'w'),ensure_ascii=False,separators=(',',':'))
