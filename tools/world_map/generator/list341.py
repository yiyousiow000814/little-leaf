# 云端城市, walking in the clouds, approved by the user (2026-12-28 11:09): roofs of small slates, square houses with round corners, real steps on six lanes (three of them keep a paved slope in the middle, houses there have cars), five fog nets, trees bent by the west wind
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_m3=Counter();_D=json.load(open('/tmp/h/plan_云端城市.json'));_F=['错缝石板',.9,.55,['#d6cfc1','#cac3b5','#dfd8cb'],'#a8a092'];_T=['错缝石板',1.1,.45,['#dcd0b6','#d2c5aa','#e4d9c2'],'#b3a68a']
streets(W,_D,{r['名字']:_T if r['路面']=='石阶' else _F for r in _D['改路']},wipe=('星图阶','纸鸢阶','望云阶'),n=_m3)
for r in RD:
    if r.get('n') in('星图阶','纸鸢阶','望云阶') and r['c']=='lane' and not r.get('gone'):
        g=[z for n,_,Z in W['surf']['own'] if n==r['n'] for z in Z];l=r['l'].intersection(unary_union(g).buffer(.1)).difference(unary_union([Polygon()]+[a['g'].buffer(.4) for a in AR if a['k'] in('dvf','dvg','dvs') and a['g'].distance(r['l'])<6]+[Point(p[1],p[2]).buffer(7.2) for p in PT if p[0][:3]=='car' and r['l'].distance(Point(p[1],p[2]))<7]+[q['l'].buffer(q['w']/2+(q.get('sw') or 0)+2.6) for q in RD if q is not r and not q.get('gone') and q['c'] in('street','main','lane') and q['l'].distance(r['l'])<1]))
        for u in getattr(l,'geoms',[l]):
            if u.geom_type=='LineString' and u.length>4: LN.append(dict(k='stairs',l=u,n=r['n']));_m3['stairs m']+=round(u.length)
roofs(BL,IDS4['云端城市'],_D['配色']['屋顶'],kinds=('gable','hip','dome','cone'),skip={15},to={'gable':'hip'},n=_m3)
for i in IDS4['云端城市']:
    if BL[i]['k']=='shed': roofs(BL,[i],['#9aa0a6','#8f959b'],kinds=('gable','hip'),sheds=True,n=Counter())
_N=Near(W,box(14100,2900,14260,3040));_bt=STRtree([b['g'] for b in BL])
for t in _D['街上的造型']:
    P=Polygon(ring(t['边']));q=_N.place(P,far=6,house=1,door=1,line=.15,pts=1.2,mine=.35)
    if not q: _m3['net left out']+=1;t['拿掉']=1;continue
    P=affinity.translate(P,*q);t['边']=ring(list(P.exterior.coords));put(BL,P,t,t['颜色'],_bt);_m3['net'+(' moved' if math.hypot(*q)>0 else '')]+=1
_D['街上的造型']=[t for t in _D['街上的造型'] if not t.get('拿掉')];json.dump(_D,open('/tmp/h/plan_云端城市_放好.json','w'),ensure_ascii=False,indent=0);print('341',dict(_m3))
