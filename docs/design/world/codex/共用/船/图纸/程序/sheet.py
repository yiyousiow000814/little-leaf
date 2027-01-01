# 排图纸：一张图里放几个图，图上写尺寸、零件号
import numpy as np,eng
from PIL import Image,ImageDraw,ImageFont
BG=(250,248,242);INK=(34,40,42);RED=(176,62,40);RL=(214,160,146);BLUE=(38,86,128);GREY=(120,122,120)
FP='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc';_f={}
def font(n):
  if n not in _f:_f[n]=ImageFont.truetype(FP,n)
  return _f[n]
def tw(t,n):return font(n).getlength(t)
def fm(v):return f'{v:.3f}'.rstrip('0').rstrip('.') if abs(v)<9.9995 else f'{v:.2f}'
def fmm(v):return f'{v*1000:.1f}'.rstrip('0').rstrip('.')
class Fig:
  # left/right/bottom/top：几排尺寸，每排 [(从,到,前面的字)]，米，在画面坐标里
  def __init__(s,title,ps,view,S,box=None,cut=None,left=(),right=(),bottom=(),top=(),calls=None,unit='mm',fs=28,frame=False,bar=None,note=None,names=None,line=True,flat=False,extra=None):
    lo,hi=extent(ps,view,cut);b=box or (lo[0],hi[0],lo[1],hi[1]);s.b=b;s.S=S;s.fs=fs;s.u=fm if unit=='m' else fmm
    s.im,s.id=eng.render(ps,view,S,(b[0]-4/S,b[1]+4/S,b[2]-4/S,b[3]+4/S),cut,line=line,flat=flat);s.w,s.h=s.im.size;s.title=title;s.d=dict(left=left,right=right,bottom=bottom,top=top);s.frame=frame;s.note=note
    s.ps=ps;s.calls=calls;s.extra=extra;s.st=fs*2.1;s.bar=bar
    m=dict(left=0,right=0,bottom=0,top=0)
    for k,L in s.d.items():
      if k in('left','right'):m[k]=sum(max(tw(t[2]+s.u(abs(t[1]-t[0])),fs) for t in row)*.5+fs*1.1+max(tw(t[2]+s.u(abs(t[1]-t[0])),fs) for t in row)*.5 for row in L if row)
      else:m[k]=s.st*len(L)
    s.sh={}
    for k in('left','right'):
      for n,row in enumerate(s.d[k]):
        if any(abs(t[1]-t[0])*S<fs*1.5 for t in row):
          w=max(tw(t[2]+s.u(abs(t[1]-t[0])),fs) for t in row)*.55;s.sh[k,n]=w;m[k]+=w
    s.cl=s.cr=[];s.dl=m['left']
    if calls is not None:s._calls(calls,names)
    if s.cl:m['left']+=max(tw(c[2],fs) for c in s.cl)+fs*3
    if s.cr:m['right']+=max(tw(c[2],fs) for c in s.cr)+fs*3
    for k in('bottom','top'):   # 写不进去的字放在右边，要留位置
      for row in s.d[k]:
        for a,b_,t in row:
          w=tw(t+s.u(abs(b_-a)),fs)
          if abs(b_-a)*S<w+fs*1.2:m['right']=max(m['right'],4+(max(a,b_)-b[0])*S+12+w-s.w)
    s.m=m;n=max(len(s.cl),len(s.cr))*fs*1.45;s.ex=max(0,n-s.h)
    if s.bar:m['bottom']+=fs*2
    nt=[tw(x,fs) for x in note.split('\n')] if note else [0]
    s.W=max(m['left']+s.w+m['right'],tw(title,int(fs*1.15)),max(nt));s.H=fs*2.2+m['top']+s.h+s.ex+m['bottom']+(len(nt)*fs*1.4 if note else 0)
  def _calls(s,mode,names):
    id_=s.id;seen={}
    for i in np.unique(id_[id_>=0]):
      p=s.ps[i];
      if getattr(p,'no',None) is None:continue
      m=id_==i;n=m.sum()
      if n<14:continue
      if p.no not in seen or n>seen[p.no][0]:seen[p.no]=(n,i,m)
    pts=[]
    for no,(n,i,m) in seen.items():
      # 取最靠里的一点
      q=m.copy();
      for _ in range(40):
        r=q.copy();r[1:]&=q[:-1];r[:-1]&=q[1:];r[:,1:]&=q[:,:-1];r[:,:-1]&=q[:,1:];r[0]=r[-1]=0;r[:,0]=r[:,-1]=0
        if not r.any():break
        q=r
      y,x=np.nonzero(q);k=np.argmin(np.abs(x-np.median(x))+np.abs(y-np.median(y)));pts.append((x[k],y[k],f'{no} {s.ps[i].name}',n))
    if mode!='all' and isinstance(mode,int):pts=sorted(pts,key=lambda t:-t[3])[:mode]
    pts=[t[:3] for t in pts]
    pts.sort(key=lambda t:t[0]);cap=max(1,int((s.h*1.25)//(s.fs*1.45)))
    L=[p for p in pts if p[0]<s.w/2];R=[p for p in pts if p[0]>=s.w/2]
    while len(L)>len(R)+1:R.insert(0,L.pop())
    while len(R)>len(L)+1:L.append(R.pop(0))
    if any(s.d['left']) and len(pts)*s.fs*1.45<max(s.h*1.15,s.fs*9):R=L+R;L=[]
    s.cl=sorted(L,key=lambda t:t[1]);s.cr=sorted(R,key=lambda t:t[1])
  def draw(s,I,d,x,y):
    fs=s.fs;u=s.u;d.text((x,y),s.title,font=font(int(fs*1.15)),fill=INK);X=x+s.m['left'];Y=y+fs*2.2+s.m['top']+s.ex/2;I.paste(s.im,(int(X),int(Y)));X,Y=int(X),int(Y)
    if s.frame:d.rectangle([X,Y,X+s.w,Y+s.h],outline=(190,186,176),width=2)
    px=lambda r:X+4+(r-s.b[0])*s.S;py=lambda v:Y+4+(s.b[3]-v)*s.S
    def lab(cx,cy,t):w=tw(t,fs);d.rectangle([cx-w/2-5,cy-fs*.62,cx+w/2+5,cy+fs*.62],fill=BG);d.text((cx-w/2,cy-fs*.58),t,font=font(fs),fill=RED)
    def arrow(a,b):
      d.line([a,b],fill=RED,width=3);L=np.hypot(b[0]-a[0],b[1]-a[1]);
      if L<1:return
      t=((b[0]-a[0])/L,(b[1]-a[1])/L);k=min(12,L*.4)
      for p,q in((a,1),(b,-1)):
        for z in(-1,1):d.line([p,(p[0]+q*t[0]*k-z*t[1]*k*.45,p[1]+q*t[1]*k+z*t[0]*k*.45)],fill=RED,width=3)
    if s.extra:s.extra(d,px,py)
    for side,sg in(('left',-1),('right',1)):
      off=fs*.4
      for n_,row in enumerate(s.d[side]):
        if not row:continue
        W=max(tw(t[2]+u(abs(t[1]-t[0])),fs) for t in row);off+=W/2+fs*.4;cx=(X if sg<0 else X+s.w)+sg*off;last=None
        for a,b,t in row:
          ya,yb=py(a),py(b);
          for q in(ya,yb):d.line([(cx-sg*-8,q),((X if sg<0 else X+s.w)+(-sg)*min(s.w*.45,30),q)],fill=RL,width=1)
          arrow((cx,ya),(cx,yb));t=t+u(abs(b-a))
          if abs(yb-ya)<fs*1.5:
            d.text((cx-tw(t,fs)-12 if sg<0 else cx+12,(ya+yb)/2-fs*.58),t,font=font(fs),fill=RED)
          else:lab(cx,(ya+yb)/2,t)
        off+=W/2+fs*.4+s.sh.get((side,n_),0)
    for side,sg in(('bottom',1),('top',-1)):
      for n,row in enumerate(s.d[side]):
        cy=(Y+s.h if sg>0 else Y)+sg*(s.st*(n+.62))
        for a,b,t in row:
          xa,xb=px(a),px(b)
          for q in(xa,xb):d.line([(q,cy+sg*8),(q,(Y+s.h if sg>0 else Y)-sg*min(s.h*.3,24))],fill=RL,width=1)
          arrow((xa,cy),(xb,cy));t=t+u(abs(b-a));w=tw(t,fs)
          if abs(xb-xa)<w+fs*1.2:d.text((max(xa,xb)+8,cy-fs*.58),t,font=font(fs),fill=RED)
          else:lab((xa+xb)/2,cy,t)
    for C,sg in((s.cl,-1),(s.cr,1)):
      if not C:continue
      n=len(C);st=fs*1.45;ys=[c[1]+Y for c in C];
      lo=Y-s.ex/2;
      for i in range(1,n):ys[i]=max(ys[i],ys[i-1]+st)
      over=ys[-1]-(Y+s.h+s.ex/2-fs*.5)
      if over>0:
        ys[-1]-=over
        for i in range(n-2,-1,-1):ys[i]=min(ys[i],ys[i+1]-st)
      for c,yy in zip(C,ys):
        ax,ay=X+c[0],Y+c[1];tx=(X-s.dl-fs*1.2) if sg<0 else X+s.w+fs*1.6;d.line([(ax,ay),(tx,yy)],fill=BLUE,width=2);d.ellipse([ax-5,ay-5,ax+5,ay+5],fill=BLUE)
        d.text((tx-tw(c[2],fs)-6 if sg<0 else tx+6,yy-fs*.58),c[2],font=font(fs),fill=BLUE)
    yb=Y+s.h+s.ex/2+s.m['bottom']
    if s.bar:
      L=s.bar*s.S/1000;cy=yb-fs;d.line([(X,cy),(X+L,cy)],fill=RED,width=4);[d.line([(q,cy-8),(q,cy+8)],fill=RED,width=4) for q in(X,X+L)];d.text((X+L+12,cy-fs*.58),f'{s.bar} 毫米',font=font(fs),fill=RED)
    if s.note:
      for i,t in enumerate(s.note.split('\n')):d.text((x,yb+6+i*fs*1.4),t,font=font(fs),fill=INK)
class Text:
  def __init__(s,title,rows,fs=30,cw=None):
    s.t=title;s.r=rows;s.fs=fs;n=max(len(r) for r in rows);s.cw=[max([tw(str(r[i]),fs) for r in rows if i<len(r) and len(r)>1]+[0])+fs*1.3 for i in range(n)];s.W=max(sum(s.cw),max([tw(r[0],fs) for r in rows if len(r)==1]+[0]),tw(title,int(fs*1.15)));s.H=fs*2.2+len(rows)*fs*1.5
  def draw(s,I,d,x,y):
    d.text((x,y),s.t,font=font(int(s.fs*1.15)),fill=INK);y+=s.fs*2
    for r in s.r:
      X=x
      for i,t in enumerate(r):d.text((X,y),str(t),font=font(s.fs),fill=RED if i==1 and len(r)==2 else INK);X+=s.cw[i]
      y+=s.fs*1.5
def extent(ps,view,cut=None):
  R,U,W=[np.array(x,float) for x in eng.VIEWS[view]];a=[];
  for p in ps:
    a.append([(p.V@R).min(),(p.V@U).min(),(p.V@R).max(),(p.V@U).max()])
  a=np.array(a);return a[:,:2].min(0),a[:,2:].max(0)
def page(path,title,figs,right='',W=3600,gap=90,note=None,q=76):
  # 一行一行放；高的先放，矮的叠在同一列
  M=60;x=M;y=150;cols=[];placed=[];rowh=0
  for f in figs:
    if f=='换行':x=M;y+=rowh+gap*.7;rowh=0;cols=[];continue
    done=False
    for c in cols:   # 叠在前面矮的图下面
      if c[1]+gap*.6+f.H<=y+rowh+2 and f.W<=c[2]+8:placed.append((f,c[0],c[1]+gap*.6));c[1]+=gap*.6+f.H;done=True;break
    if done:continue
    if x+f.W>W-M and x>M:x=M;y+=rowh+gap*.7;rowh=0;cols=[]
    placed.append((f,x,y));cols.append([x,y+f.H,f.W]);rowh=max(rowh,f.H);x+=f.W+gap
  W=int(max(W*.55,max(p[1]+p[0].W for p in placed)+M,M*2+tw(title,52)+tw(right,28)+80));H=int(y+rowh+70+(len(note.split('\n'))*46+10 if note else 0));I=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(I);d.text((M-10,38),title,font=font(52),fill=INK);d.text((W-M-tw(right,28),58),right,font=font(28),fill=GREY)
  for f,x,y_ in placed:f.draw(I,d,x,y_)
  if note:
    for i,t in enumerate(note.split('\n')):d.text((M,H-56-46*(len(note.split('\n'))-1-i)),t,font=font(32),fill=INK)
  I.save(path,quality=min(q,70),optimize=True,progressive=True);return I.size
def catalog(path,title,G,right,W=3600,side=330,fs=24,shapes=None):
  # 每个零件一格：两三个面、三边大小、材质
  figs=[]
  for g in G:
    p=g[0]
    if getattr(p,'skip',0):continue
    sz=np.maximum(p.size,1e-5);ax=np.argsort(sz)
    v0='上' if sz[1]==sz.min() and sz[1]<.5*np.sort(sz)[1] else '右' if sz[0]==sz.min() and sz[0]<.6*np.sort(sz)[1] else '前'
    v1={'前':'右','上':'前','右':'前'}[v0];one=[p];S=min(side/extentmax(p,v0),side/extentmax(p,v1),40000)
    a=Cell(p,len(g),v0,v1,S,fs,shapes[p.no] if shapes else None);figs.append(a)
  return page(path,title,figs,right,W,gap=56)
def t_end(ax,h):return {0:'X = ',1:'离地 ',2:'Z = '}[ax]+f'{h*1000:.0f} 切开'
def slender(p,ax):   # 长零件：靠两头各切一刀
  T=p.pr['P'][p.I];out=[];o=[i for i in range(3) if i!=ax]
  for f in(.03,.97):
    h=p.lo[ax]+p.size[ax]*f;q=eng.cut(T,ax,h)
    if not len(q):return None
    q=q.reshape(-1,2);a,b=q.min(0),q.max(0);out.append((h,a[0],b[0]-a[0],a[1],b[1]-a[1]))
  out=[(h,a,a+w,c,c+e) for h,a,w,c,e in out]
  if max(x[2]-x[1] for x in out)<1e-3 or max(x[4]-x[3] for x in out)<1e-3:return None
  return out
def SB(vv,a,b,c,e):  # 切口范围换成画面坐标
  return dict(右=(-e,-c,a,b),上=(a,b,-e,-c),前=(a,b,c,e))[vv]
def extentmax(p,v):lo,hi=extent([p],v);return max(hi-lo)
class Cell:
  def __init__(s,p,n,v0,v1,S,fs,sh):
    s.p=p;s.fs=fs;q=[p];names=dict(前='前面',右='右面',上='上面')
    def F(v,t,cut=None):
      lo,hi=extent(q,v);return Fig(t,q,v,S,left=[[(lo[1],hi[1],'')]],bottom=[[(lo[0],hi[0],'')]],cut=cut,fs=fs)
    g=getattr(p,'glass',0);p.glass=0;rev=sh and sh['形']=='旋转体'
    ax=int(np.argmax(p.size));o=np.sort(p.size)
    if o[2]>7*o[1] and o[0]>2e-3 and sh and sh['形']!='旋转体':
      sl=slender(p,ax)
      if sl:
        vv='右上前'[ax];S2=S
        S2=min(190/max(max(x[2]-x[1],x[4]-x[3]) for x in sl),30000);s.f=[]
        if max(abs(sl[0][i]-sl[1][i]) for i in(1,2,3,4))<3e-4:sl=sl[:1]
        for h,a,b,c,e in sl:
          s.f.append(Fig(t_end(ax,h),q,vv,S2,box=SB(vv,a,b,c,e),cut=h if vv!='上' else h,left=[[SB(vv,a,b,c,e)[2:]+('',)]],bottom=[[SB(vv,a,b,c,e)[:2]+('',)]],fs=fs))
        s.long=f'全长 {fmm(p.size[ax])}'
      else:s.f=[F(v0,names[v0]),F(v1,names[v1])]
    elif rev and sh['轴']=='Y':s.f=[F('前','前面'),F('前','切开',p.c[2])]
    elif rev and sh['轴']=='Z':s.f=[F('前','前面'),F('右','切开',p.c[0])]
    elif rev:s.f=[F('右','右面'),F('前','切开',p.c[2])]
    else:s.f=[F(v0,names[v0]),F(v1,names[v1])]
    p.glass=g;s.t=f'{p.no}  {p.name}'+getattr(p,'more','')+(f'  ×{n}' if n>1 else '');m=p.label+('  '+p.hex if p.hex else '');s.sub=m;s.ex=[s.long] if hasattr(s,'long') else []
    if sh:
      if sh['形'] in('方块','方框') and sh['角圆']>.3:s.ex+=[f"角圆 {sh['角圆']:g}"]
      if sh['形']=='方框':s.ex=[f"边宽 {sh['边宽'][0]:g}"+(f" / {sh['边宽'][1]:g}" if abs(sh['边宽'][0]-sh['边宽'][1])>.3 else '')]+s.ex
      if rev and len(sh['剖线'])<=40:s.ex=[f"最大直径 {2*max(r for _,r in sh['剖线']):.4g}"]
    s.W=max(sum(f.W for f in s.f)+36,tw(s.t,fs+6),tw(s.sub+'  '+'  '.join(s.ex),fs)+40)+30;s.H=max(f.H for f in s.f)+fs*3.6+24
  def draw(s,I,d,x,y):
    d.rectangle([x-12,y-12,x+s.W-14,y+s.H-14],outline=(216,211,198),width=2);d.text((x,y),s.t,font=font(s.fs+6),fill=BLUE);y1=y+s.fs*1.7
    d.rectangle([x,y1+3,x+s.fs,y1+s.fs+3],fill=tuple(int(c*255) for c in s.p.rgb),outline=INK);d.text((x+s.fs+10,y1),s.sub+('  ' if s.ex else '')+'，'.join(s.ex),font=font(s.fs),fill=INK);X=x
    for f in s.f:f.draw(I,d,X,y+s.fs*3.4);X+=f.W+36
