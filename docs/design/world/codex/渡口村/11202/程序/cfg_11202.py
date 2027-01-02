exec(open('/tmp/w/site11202.py').read())
CFG.update(石墙=False,院子海拔=50.83,两截门=False,墙脚=-1.6,石脚底=-1.55)
CFG['静']=dict(石脚='c0b08c',立面='ab9b78',踏面='cbbfa3');E0=HS[HID]['外观'];E0['墙料']='#d6b985'
def _t():
    sidestair('front_steps',-.78,.74,1.25,-.02,lambda u:YD,tr=.28)
    # 木架：地梁、楼层横梁、檐梁、柱子、角撑
    wd=np.array(lin('6f4b35'));q=np.random.default_rng(4);t=.16
    def beam(L,x0,x1,z0,z1,fr,k=1.,t=t): # 一根木头，露出墙面 3 厘米
        d=V((x1-x0,0,z1-z0));l=d.length;a=math.atan2(d.z,d.x);box((l,.09,t),((x0+x1)/2,-.015,(z0+z1)/2),rot=M.Rotation(-a,3,'Y'),axis=0,col=wd*k*q.uniform(.95,1.05),bev=.012,kind=1.1,va=.02);handcut(q,.006)
    def face(fr,W,wins,door):
        h=W/2;n0=len(H.v)
        sz=.20
        for a,b in ([(-h,door[0]),(door[1],h)] if door else [(-h,h)]):beam(0,a,b,sz,sz,fr)
        beam(0,-h-.02,h+.02,2.80,2.80,fr,t=.20);beam(0,-h-.02,h+.02,5.16,5.16,fr)
        for lo,hi,ws,tp in((.28,2.70,wins[0],0),(2.90,5.08,wins[1],1)):
            xs=[-h+.08,h-.08]
            for c,w,b_,hh in ws:
                xs+=[c-w/2-.21,c+w/2+.21]
                beam(0,c-w/2-.13,c+w/2+.13,b_-.20,b_-.20,fr,t=.12)
                if hi-(b_+hh+.17)>.2:beam(0,c-w/2-.13,c+w/2+.13,b_+hh+.14,b_+hh+.14,fr,t=.12)
            if door and not tp:xs+=[door[0]-.06,door[1]+.06]
            xs=sorted(xs);ex=[]
            for a,b in zip(xs[:-1],xs[1:]):
                m=[c for c,w,b_,hh in ws if a<c<b]
                if b-a>2.1 and not m and not(door and not tp and a<0<b and b-a<2):ex.append((a+b)/2)
            for x in sorted(xs+ex):beam(0,x,x,lo,hi,fr,t=.15)
            for s in(-1,1):beam(0,s*(h-.16),s*(h-.16-.52),lo+(.10 if tp else 1.0),hi-(.10) if tp else hi-.05,fr,.97,t=.13) if not any(abs(c-s*(h-.45))<w/2+.5 for c,w,b_,hh in ws) else None
        if fr is not None:
            for i in range(n0,len(H.v)):H.v[i]=tuple(fr@V(H.v[i]))
    SW=[[(w['中'],w['宽'],w['底']+(2.75 if w['层']==2 else 0),w['高']) for w in E0['窗'] if w['面']=='S' and w['层']==k] for k in(1,2)]
    face(None,2*hw,SW,(-.69,.65))
    for f,s in(('W',-1),('E',1)):
        ww=[[((w['中']-De/2)*(-s if 0 else (1 if s>0 else -1)),w['宽'],w['底']+(2.75 if w['层']==2 else 0),w['高']) for w in E0['窗'] if w['面']==f and w['层']==k] for k in(1,2)]
        face(M.Translation((s*hw,De/2,0))@M.Rotation(s*pi/2,4,'Z'),De,ww,None)
        # 山墙上的木架
        n0=len(H.v)
        for z in(6.9,8.5):w_=De/2*(10.65-z)/5.3-.12;beam(0,-w_,w_,z,z,None)
        for x in(-2.6,-.72,.72,2.6):beam(0,x,x,5.24,min(6.84,10.3-abs(x)),None,t=.15)
        for x in(-1.5,1.5):beam(0,x,x,6.98,8.42 if abs(x)<2 else 7,None,t=.14)
        beam(0,0,0,8.58,10.35,None,t=.15)
        fr=M.Translation((s*hw,De/2,0))@M.Rotation(s*pi/2,4,'Z')
        for i in range(n0,len(H.v)):H.v[i]=tuple(fr@V(H.v[i]))
    part('timber',HX)
    barrel('rain_barrel',5.05,-.42);bench('bench',3.95,-.34,YD,1.3);site()
CFG['东西']=_t
