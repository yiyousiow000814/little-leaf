# 路灯第二轮，接小空隙：python3 fixlamps2.py 接好五款以后的款式夹 新款式夹   （2027-01-01）
# 数都在低的那款的坐标里（跟 fixlamps.py 一样）；高的、远的用同一组数。加的零件记在 lampadds.json，画图纸时照它起名
import sys,os,glob,json,numpy as np
from fixlamps import *
c8=lambda x,z,r,n=12:[(x+r*np.cos(a),z+r*np.sin(a)) for a in np.linspace(0,2*np.pi,n+1)[:-1]]
disc=lambda x,z,r,y0,y1,n=12:prism(c8(x,z,r,n),y0,y1)
D=lambda name,mat,x,z,r,y0,y1,c=.3:('add',name,mat,disc(x,z,r,y0,y1,16),c)
B=lambda name,mat,lo,hi,c=.3:('add',name,mat,box(lo,hi),c)
OPS={
'千层湾_梯田路和街上':[B('帽底板','木',(-.049,4.1215,-.048),(.049,4.134,.049))],
'小叶镇_大街':[D('灯芯托杆','铁',.012,0,.006,3.50,3.632)],
'沙漠绿洲_墙上':[('ext','斜撑','旧木',-.315,+1,.0042)],
'樱花小镇_大街':[D('箍垫','铜',0,0,.041,1.880,1.892),D('箍垫','铜',0,0,.0425,1.944,1.956)],
'灯河港_街上':[D('铁柱垫','铁',0,.001,.098,.918,.9285),D('铜箍垫','铜',0,.001,.072,3.046,3.056),('each','边花瓣',('边花托','边花苞'))],
'灯河港_墙上':[D('花托底','铜',0,.225,.020,-.0615,-.0565)],
'热带岛屿_路边':[D('竹节垫','竹',0,-.001,.0445,3.055,3.064)],
'长桥镇_大街':[B('柱顶板底','铆铁',(-.0853,3.390,-.0853),(.0853,3.402,.0853)),B('横梁底','铆铁',(-.083,4.0265,-.628),(.083,4.0345,.628))],
'雪笠村_村口和路口':[('spoke',)],
'森林小镇_街上':[D('玻璃托杆','铜',0,0,.0055,3.20,3.4435),D('铜箍底','铜',0,0,.072,3.196,3.204)],
'星川_墙上':[B('墙垫','金属',(-.016,-.50,.022),(.016,-.24,.0336)),('to','光条','叶片里面',.0005)],
'星川_步行街':[('to','矮片光条','矮片里面',.0005)],
'贝壳岛_墙上':[('to','尖螺','墙片',.0008)],
'红岩村_路边':[D('陶卷垫','陶',0,0,.045,.2985,.3045,.23)],
'鹿鸣原_街上':[('ear',1),('ear',2),('ear',3)],
'海边小镇_大街和海边':[D('灯顶底','漆蓝',0,0,.184,4.0115,4.0175),D('蓝圈垫','漆蓝',0,0,.0636,2.664,2.672),D('蓝圈垫','漆蓝',0,0,.118,.444,.452)],
'海边小镇_巷子墙上':[D('灯顶底','漆蓝',0,.185,.147,.2695,.2755)],
'雾泉乡_坡上':[('cap',)],'雾泉乡_墙上':[('cap',)],
'雪山村庄_大街':[D('托盘底','旧铁',0,0,.0899,2.902,2.910)],
'枫林城_大街':[('down',)],'枫林城_巷子檐下':[('eave',)]}
def near2(a,b,S):
  d,k=cKDTree(S(b)).query(S(a));o=np.argsort(d)[:6];r=min(zip(pt(S(a)[o],b.pr['P'][b.I]),S(a)[o]),key=lambda z:z[0][0]);return r[0][0],r[0][1]-r[1]
if __name__=='__main__':
  A=sys.argv[1:3];_s=sys.argv;sys.argv=['x',A[0]];exec(open('gaps.py').read().split("def one(f)")[0].replace("A=sys.argv[1:];sys.argv=['x',A[0]];",''));S=lambda p:p.__dict__.setdefault('smp',smp(p))
  SRC,OUT=A[0]+'/模型',A[1]+'/模型';R={}
  for key,ops in OPS.items():
    st=[key] if '墙' in key or '檐' in key else [key+'_低',key+'_高'];ps,AL,_,g0=lamps.load(f'{SRC}/{st[0]}.glb');of=lambda n:[p for p in ps if p.name==n or p.name.rstrip('0123456789甲乙')==n];mv=[];ad=[]
    for o in ops:
      if o[0]=='add':ad.append(o[1:])
      elif o[0]=='to':
        a=of(o[1])[0];bs=of(o[2])
        d,v=min((near2(a,b,S) for b in bs),key=lambda z:z[0]);mv.append(([a],v*(1+o[3]/d)));print(key,o[1],round(d*1000,1),(v*1000).round(1))
      elif o[0]=='ear':
        k=o[1];a=[p for p in ps if p.name==f'麦穗{k}'][0];b=[p for p in ps if p.name==f'麦秆{k}'][0];grp=[p for p in ps if p.name.startswith(f'麦芒{k}')]+[a];d,v=near2(a,b,S);mv.append((grp,v*(1+.0005/d)));print(key,k,len(grp),round(d*1000,1))
      elif o[0]=='each':
        for a in of(o[1]):
          d,v=min((near2(a,b,S) for n in o[2] for b in of(n) if np.linalg.norm(b.c-a.c)<.35),key=lambda z:z[0]);mv.append(([a],v*(1+.0005/max(d,1e-6)))) if d>.0006 else 0
        print(key,o[1],len(mv))
      elif o[0]=='ext':ad.append(o)
      elif o[0]=='down':a=[p for p in ps if p.name=='六角板' and p.c[1]<3.45];assert len(a)==1;mv.append((a,np.array([0,-.0032,0])))
      elif o[0]=='eave':   # 灯箱顶板和瓦顶中间两块小木托
        T=of('檐底')[0];T=T.pr['P'][T.I]
        for x in(-.100,.100):
          y=min(hit(T,np.array([x+a+1e-4,.465,z+1e-4]),np.array([0,1.,0]))[0] for a in(-.014,.014) for z in(.06,.095,.13))+.465;ad.append(('檐托','木',box((x-.014,.470,.060),(x+.014,y+.004,.130)),.35))
        print(key,'檐托高',round((y-.473)*1000,1))
      elif o[0]=='cap':
        t=of('顶木')[0];hx=t.size[0]/2;c=t.c;ad.append(('顶木底','木',box((c[0]-hx*.985,t.lo[1]+.0005,c[2]-hx*.985),(c[0]+hx*.985,t.lo[1]+.006,c[2]+hx*.985)),.32))
      elif o[0]=='spoke':   # 灯筒上面的木箍伸四根小木条，顶住两层蓑衣
        I,O,H=of('蓑衣里层')[0],of('蓑衣外层')[0],[p for p in of('灯筒木箍') if p.c[1]>3.5][0];TI,TO=(p.pr['P'][p.I] for p in(I,O));y=H.c[1];q=[]
        for t in np.arange(0,360,7.5):
          d=np.array([np.cos(np.radians(t)),0,np.sin(np.radians(t))]);a,b=hit(TI,np.array([1e-4,y,2e-4]),d),hit(TO,np.array([1e-4,y,2e-4]),d)
          if len(a) and len(b) and .15<a[0]<b[0]<.36:q.append((b[0],t,a[0]))
        assert len(q)>4,len(q)
        for m in(45,135,225,315):
          z=[x for x in q if abs((x[1]-m+180)%360-180)<=40]
          if not z:continue
          b,t,a=min(z);d=np.array([np.cos(np.radians(t)),np.sin(np.radians(t))]);e=np.array([-d[1],d[0]])*.006;p0,p1=d*.140,d*(b+.0015);ad.append(('蓑衣撑','木',prism([tuple(p0-e),tuple(p1-e),tuple(p1+e),tuple(p0+e)],y-.006,y+.006),.55))
        print(key,'蓑衣撑',sum(x[0]=='蓑衣撑' for x in ad))
    for s in st:
      for far in(0,1):
        f=f"{SRC}/{'远/' if far else ''}{s}.glb";g,M=read(f);W={m['mat']:m for m in M};A1=next((q['extras']['lift'] for q in g.j['nodes'] if 'lift' in q.get('extras',{})),None)
        dy=0
        if A1:
          for m in M:m['POSITION']=lift(unlift(m['POSITION'],A1),AL)
        elif s.endswith('高'):dy=lamps.load(f'{SRC}/{s}.glb')[0];hh=next(p for p in dy if p.name=='顶木');
        fp=eng.parts(eng.Glb(f).prims());um={p['mat']:p for p in eng.Glb(f).prims()}
        def box_(p):V=W[p.mat]['POSITION'][np.unique(p.I)];return V.min(0),V.max(0)
        Bx=[(p,*box_(p)) for p in fp]
        for grp,v in mv:
          U=[x for x in Bx]
          for p in grp:
            x=min([x for x in U if x[0].mat==p.mat],key=lambda x:max(abs(x[1]-p.lo).max(),abs(x[2]-p.hi).max()));e=max(abs(x[1]-p.lo).max(),abs(x[2]-p.hi).max());assert e<(.02 if far else .003),(f,p.name,e);U.remove(x);W[p.mat]['POSITION'][np.unique(x[0].I)]+=v
        names=[]
        for o in ad:
          if o[0]=='ext':
            for p in of(o[1]):
              x=min([x for x in Bx if x[0].mat==p.mat],key=lambda x:max(abs(x[1]-p.lo).max(),abs(x[2]-p.hi).max()));i=np.unique(x[0].I);P=W[o[2]]['POSITION'];k=i[P[i,1]>o[3]];assert 2<len(k)<len(i);P[k,1]+=o[5]
            continue
          n,mat,Q,c=o
          if s.endswith('高') and not A1:   # 雾泉乡高的没有抬高的数，照高的顶木放
            hx=hh.size[0]/2;Q=box((-hx*.985,hh.lo[1]+.0005,-hx*.985),(hx*.985,hh.lo[1]+.006,hx*.985))
          V=np.concatenate([np.array(q,float) for q in Q]);i0=len(W[mat]['POSITION']);add(W[mat],Q,c);names.append((n,mat,i0))
        if A1:
          for m in M:m['POSITION']=lift(unlift(m['POSITION'],AL),A1)
        if not far:
          R[s]=[]
          for i,(n,mat,i0) in enumerate(names):
            i1=min([b for _,m2,b in names if m2==mat and b>i0],default=len(W[mat]['POSITION']));V=W[mat]['POSITION'][i0:i1];R[s].append((n,mat,V.min(0).round(5).tolist(),V.max(0).round(5).tolist()))
        write(f.replace(SRC,OUT),g,M)
  json.dump(R,open('lampadds.json','w'),ensure_ascii=False)
