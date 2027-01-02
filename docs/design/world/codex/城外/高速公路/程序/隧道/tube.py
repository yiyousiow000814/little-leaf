def bore():
    """一个洞的里面"""
    global row
    k=T.k;o_=k;i_=-k                   # o_：外边那面墙，i_：里边（靠另一个洞）
    near=lambda s,L,r:any(abs(s-c)<r for c in L);ob_=lambda p,s:f'{p}{T.n}_{CH(s)+1}'
    ss=np.linspace(0,LEN,int(round(LEN))+1);brk=[c+e*NW/2 for c in NS for e in(-1,1)]+[c+e*XW/2 for c in XS for e in(-1,1)]+[c+e*1.172 for c in XS for e in(-1,1)];ss=np.sort(np.r_[[s for s in ss if all(abs(s-b)>.3 for b in brk)],brk])
    inN=lambda s,x,h:(np.any([(np.abs(s-c)<NW/2) for c in NS],0) if NS else False)&(x*o_>0)&(h>HK-.01)&(h<HK+NH)
    inX=lambda s,x,h:(np.any([(np.abs(s-c)<XW/2) for c in XS],0) if XS else np.zeros(len(s),bool))&(x*i_>0)&(h>HK-.01)&(h<HK+XH)
    hole=lambda s,x,h:inN(s,x,h)|inX(s,x,h)
    hole2=lambda s,x,h:inN(s,x,h)|((np.any([(np.abs(s-c)<1.172) for c in XS],0) if XS else np.zeros(len(s),bool))&(x*i_>0))          # 墙脚：逃生门那圈绿板一直落地
    # ---- 墙、绿横条、顶
    for e in(-1,1):
        H=[HK+.35,1.0,1.5,2.0,HK+(NH if e==o_ else XH),2.70];a,b=-.02,LEN+.02;s=np.unique(np.r_[a,ss,b]);mk.TAG[0]=''
        strip('洞身','墙板',[(e*W,h) for h in H],s,C['墙板'],(-e,0),hole=hole,uvx='h',smooth=True)
        o=.035;strip('洞身','石',[(e*(W-o),HK-.3),(e*(W-o),HK+.325),(e*(W-o+.015),HK+.35),(e*W,HK+.35)],s,C['墙脚'],[(-e,0),(-e,.5),(0,1)],hole=hole2,uvx='h')
        mk.TAG[0]='绿横条';o=.045;strip('洞身','漆',[(e*W,2.70),(e*(W-o+.012),2.70),(e*(W-o),2.712),(e*(W-o),HD-.012),(e*(W-o+.012),HD),(e*W,HD)],s,C['腰线'],[(0,-1),(-e,-.5),(-e,0),(-e,.5),(0,1)])
        mk.TAG[0]='';t=np.linspace(0,np.pi/2,17);strip('洞身','拱顶',np.r_[[(e*W,HD),(e*W,3.08)],np.c_[e*W*np.cos(t),SPR+RISE*np.sin(t)]],s,C['拱顶'],np.r_[[(-e,0),(-e,0)],np.c_[-e*np.cos((t[1:]+t[:-1])/2)/W,-np.sin((t[1:]+t[:-1])/2)/RISE]],smooth=True,uv0=HD)
    # ---- 石圈，每 20 米
    mk.TAG[0]='石圈'
    for s in np.arange(20,LEN-10,RIB):
        w,o,z0=.40,.06,HD;t=np.linspace(0,np.pi,33);f=lambda o:np.r_[[(W-o,z0)],np.c_[(W-o)*np.cos(t),SPR+(RISE-o)*np.sin(t)],[(-W+o,z0)]];q=[(s-w/2,-.005),(s-w/2,o-.015),(s-w/2+.015,o),(s+w/2-.015,o),(s+w/2,o-.015),(s+w/2,-.005)];m=len(f(0));V=np.concatenate([X3(np.full(m,a),f(b)[:,0],f(b)[:,1]) for a,b in q]);F=[];D=[];T_,_=frame(s);ct=at_(s,0,2.5)
        for kk in range(5):
            for i in range(m-1):a=kk*m+i;F+=[(a,a+m+1,a+1),(a,a+m,a+m+1)];g=ct-V[a];g/=np.linalg.norm(g);D+=[g+T_*[-3,-1,0,1,3][kk]]*2
        put(ob_('洞身',s),'漆',V,F,np.array([(a,b_) for a,_ in q for b_ in np.linspace(0,18,m)]),tone(C['石圈'],.012,jr),D)
    # ================= 地面。x0..x1 是路面
    mk.TAG[0]='';xa,xb=sorted((i_*RIN(i_),o_*RIN(o_)));se=np.r_[-TH-.02,ss,LEN+TH+.02];lc=[-k*TCU+k*u for u in(4.45,8.65)]          # 两条车道的中间
    xr=np.unique(np.round(np.r_[np.linspace(xa+.30,xb-.30,9),[c+d for c in lc for d in(-1.2,-.85,-.5,0,.5,.85,1.2)]],3));tr=np.array([1-.05*sum(math.exp(-((abs(x-c)-.85)/.27)**2) for c in lc) for x in xr])
    strip('洞身','柏油',[(x,0) for x in xr],se,hexs(C['柏油'])*np.tile(tr,len(se))[:,None],(0,1),uvx=True,coll=True,smooth=True)
    for e in(-1,1):
        R=RIN(e);KB=R+.18;strip('洞身','水沟',[(e*(R-.30),0),(e*(R-.28),-.012),(e*(R-.02),-.018),(e*R,-.012)],se,C['水沟'],(0,1),uvx=True,coll=True)
        for a,b in run(-TH,LEN+TH,1.):
            if e==i_:x0,x1=sorted((e*R,e*(KB-G)));slab('洞身','石',a+G,b-G,x0,x1,-.25,HK,tone(C['路缘'],.03,jr),.022);x0,x1=sorted((e*KB,e*(W-.03)));slab('洞身','铺石',a+G,b-G,x0,x1,-.2,HK,tone(C['走道'],.025,jr),.008)
            else:
                x0,x1=sorted((e*(R+PAR+.02),e*(W-.03)));slab('洞身','铺石',a+G,b-G,x0,x1,-.2,HK,tone(C['走道'],.025,jr),.008)
        strip('洞身','铺石',[(e*R,HK-.03),(e*W,HK-.03)],se,C['灰缝'],(0,1));x0=e*(R if e==i_ else R+PAR)
        V=X3(np.repeat(se,4),np.tile([x0,x0,e*W,e*W],len(se)),np.tile([0,HK,HK,4.],len(se)));n=len(se);i,j=np.meshgrid(np.arange(n-1),np.arange(3),indexing='ij');a=(i*4+j).ravel();cm=np.array([(se[q]+se[q+1])/2 for q in i.ravel()]);kp=~((j.ravel()==2)&(np.any([np.abs(cm-c)<(NW if e==o_ else XW)/2 for c in(NS if e==o_ else XS)],0) if (NS if e==o_ else XS) else False));a=a[kp];F=np.r_[np.c_[a,a+5,a+1],np.c_[a,a+4,a+5]];COL.append(V[F].reshape(-1,3))
        for s in np.arange(6,LEN-2,12):          # 排水箅子
            T_,N_=frame(s);c=at_(s,e*(R-.15),-.012);ob=ob_('洞身',s);bx(ob,'铁',c-up*.006,T_,up,(.26,.008,.125),hexs('#45423e'),.002)
            for q in np.linspace(-.22,.22,7):bx(ob,'铁',c+T_*q+up*.004,T_,up,(.016,.008,.118),hexs(C['箅子']),0)
            for q in(-.118,.118):bx(ob,'铁',c+N_*q+up*.004,T_,up,(.26,.008,.010),hexs(C['箅子']),0)
    # ---- 外边的矮护墙：跟外面的高速护栏是同一条，凹洞前面开口
    mk.TAG[0]='护墙';R=RIN(o_);e=o_;cut=[(c-1.3,c+1.3) for c in NS];seg=[];a=-TH
    for p,q in cut+[(LEN+TH,None)]:seg.append((a,p));a=q
    pf=[(R,-.05),(R,.09),(R+.06,.34),(R+.075,.78),(R+.095,.80),(R+PAR-.02,.80),(R+PAR,.78),(R+PAR,-.05)];nd=[(-e,0),(-e,.3),(-e,.05),(-e,1),(0,1),(e,1),(e,0)]
    for a,b in seg:
        s=np.unique(np.r_[a,ss[(ss>a+.05)&(ss<b-.05)][::4],b]);strip('洞身','护墙',[(e*x,h) for x,h in pf],s,C['护墙'],nd,uvx='h',coll=True)
        for q,sg in((a,-1),(b,1)):
            P=X3(np.full(8,q),[e*x for x,_ in pf],[h for _,h in pf]);T_,_=frame(q);put(ob_('洞身',min(max(q,0),LEN-.1)),'护墙',P,[(0,1,2),(0,2,7),(2,3,7),(3,4,7),(4,5,7),(5,6,7)],None,hexs(C['护墙']),T_*sg)
        x=e*(R+.16)          # 上面一根绿扶手
        for s_ in np.linspace(a+.3,b-.3,max(2,int((b-a)/2.5)+1)):
            T_,N_=frame(s_);tube(ob_('栏杆',min(max(s_,0),LEN-.1)),'漆',[at_(s_,x,.79),at_(s_,x,1.04)],.020,hexs(C['栏杆']),8,False);bx(ob_('栏杆',min(max(s_,0),LEN-.1)),'漆',at_(s_,x,.806),T_,up,(.05,.006,.045),hexs(C['栏杆'])*.9,.002)
        for z in range(NC):
            t=np.unique(np.r_[a+.25,np.arange(np.ceil((a+.25)/2)*2,b-.25,2.),b-.25]);q=[v for v in t if CH(min(max(v,0),LEN-.1))==z]
            if q:
                q=np.array(q+[v for v in t if v>q[-1]][:1])
                if len(q)>1:tube(f'栏杆{T.n}_{z+1}','漆',X3(q,np.full(len(q),x),np.full(len(q),1.05)),.032,hexs(C['栏杆']),10)
    for c in NS:          # 凹洞前面的开口：护墙断开的地方铺平
        for a_,b_ in run(c-1.3,c+1.3,1.3):x0,x1=sorted((e*R,e*(R+PAR+.02)));slab('洞身','石',a_+G,b_-G,x0,x1,-.25,HK,tone(C['路缘'],.03,jr),.022)
        V=X3(np.array([c-1.3,c+1.3,c+1.3,c-1.3]),[e*R,e*R,e*(R+PAR+.05),e*(R+PAR+.05)],[HK]*4);COL.append(V[[0,1,2,0,2,3]])
    for s in np.arange(4,LEN,8.):          # 反光片：护墙上、里边路缘上
        T_,N_=frame(s)
        if not near(s,NS,1.6):bx(ob_('洞身',s),'反光',at_(s,o_*(R+.063),.60)-N_*o_*.004,T_,up,(.05,.035,.004),hexs(C['反光']),.001)
        if near(s,XS,LDH+1.9):continue
        c=at_(s,i_*(RIN(i_)+.09),HK);bx(ob_('洞身',s),'铁',c+up*.014,T_,up,(.055,.016,.045),IR,.008)
        for q in(-1,1):bx(ob_('洞身',s),'反光',c+up*.016+T_*q*.054,T_,up,(.004,.010,.034),hexs(C['反光']),.002)
    # ---- 标线：两边边线、中间实线（洞里不换道），箭头，反光路钉
    mk.TAG[0]=''
    for u,w in zip(LN_,(.15,.13,.15)):x=k*(u-TCU);strip('洞身','标线',[(x-w/2,.005),(x+w/2,.005)],se,C['标线'],(0,1),uvx=True)
    for c in lc:
        for s in np.arange(22,LEN-15,110.):
            s_=s if k<0 else LEN-s;L,h_,w=6.,2.4,.085;t=np.linspace(0,L-h_,8);d=-k;Q=[(s_+d*(v-L/2),c+q*w) for v in t for q in(-1,1)];F=[f for i in range(7) for f in((2*i,2*i+1,2*i+3),(2*i,2*i+3,2*i+2))];n=len(Q);Q+=[(s_+d*(L/2-h_),c-.26),(s_+d*(L/2-h_),c+.26),(s_+d*L/2,c)];F.append((n,n+1,n+2));Q=np.array(Q);put(ob_('洞身',s_),'标线',X3(Q[:,0],Q[:,1],np.full(len(Q),.005)),F,Q[:,::-1],hexs(C['标线']),up)
    for s in np.arange(9,LEN-4,18.):
        for u in LN_:
            T_,N_=frame(s);c=at_(s,k*(u-TCU)+(.17 if u>10 else -.17 if u<3 else 0)*k,.004);bx(ob_('洞身',s),'石',c+up*.012,T_,up,(.060,.013,.065),hexs('#d9d3c4'),.006)
            for q in(-1,1):bx(ob_('洞身',s),'反光',c+up*.0135+T_*q*.0585,T_,up,(.003,.009,.052),hexs('#fff6dc'),.001)
    # ================= 灯：两边各一条不断的灯槽，里面一段一段亮
    mk.TAG[0]='灯';LX=4.35;LH=VH(LX)-.20;dv=np.array([-.45,-.893]);tv=np.array([dv[1],-dv[0]])          # dv：灯朝哪里（右边那条：往里、往下）
    lsn=np.arange(4,LEN-2,LAMP)
    for e in(-1,1):
        g=lambda a,b:(e*(LX+dv[0]*a+tv[0]*b),LH+dv[1]*a+tv[1]*b);pf_=[g(-.06,-.15),g(.0,-.16),g(.05,-.16),g(.05,-.125),g(.03,-.12),g(.03,.12),g(.05,.125),g(.05,.16),g(.0,.16),g(-.06,.15),g(-.06,-.15)];mid=g(0,0);nd=[((a[0]+b[0])/2-mid[0],(a[1]+b[1])/2-mid[1]) for a,b in zip(pf_[:-1],pf_[1:])];nd[4]=(e*dv[0],dv[1]);s=np.r_[1.2,np.arange(4,LEN-3,4.),LEN-1.2]
        strip('灯','漆',pf_,s,C['灯槽'],nd)
        for q,sg in((s[0],-1),(s[-1],1)):P=X3(np.full(10,q),[a for a,_ in pf_[:-1]],[b for _,b in pf_[:-1]]);T_,_=frame(q);put(ob_('灯',q),'漆',P,[(0,1,8),(0,8,9),(1,2,3),(1,3,4),(1,4,5),(1,5,8),(5,6,8),(6,7,8)],None,hexs(C['灯槽']),T_*sg)
        for s_ in lsn:
            T_,N_=frame(s_);ax=N_*e*dv[0]+up*dv[1];c=at_(s_,e*LX,LH);tz=at_(s_+.5,0,0)-at_(s_-.5,0,0);tz/=np.linalg.norm(tz);bx(ob_('灯',s_),'灯罩',c+ax*.040,tz,ax,(LAMPL/2,.016,.112),hexs('#ffe9c4'),.012)
            for q in(-1.2,1.2):x=e*(LX+.03);bar(ob_('灯',s_),'漆',at_(s_+q,x,LH+.05),at_(s_+q,x+e*.02,VH(x)+.02),.05,.02,hexs(C['灯槽'])*.9,0,up=T_)
            LAMPS.append(dict(洞=T.n,s=float(s_),位置=[float(v) for v in c+ax*.07],朝=[float(v) for v in ax],沿线=[float(v) for v in tz]))
    # ================= 凹洞（外边墙）：消防箱 + 电话
    for c in NS:
        e=o_;ob=ob_('凹洞',c);mk.TAG[0]='凹洞';T_,N_=frame(c);o=-N_*e;O=at_(c,e*W,HK);u=np.cross(up,o);P=lambda a,h,d:O+u*a+up*h+o*d;nh=NW/2;a,b=c-nh,c+nh;V=lambda s,d,h:at_(s,e*(W+d),HK+h)
        for m_ in range(4):
            a_,b_=a+m_*.5,a+m_*.5+.5
            for h0,h1 in((0,.6),(.6,1.2),(1.2,1.8),(1.8,NH)):quad(ob,'墙板',[V(a_,ND,h0),V(b_,ND,h0),V(b_,ND,h1),V(a_,ND,h1)],hexs(C['墙板']),o,np.array([(a_,h0),(b_,h0),(b_,h1),(a_,h1)]))
            quad(ob,'拱顶',[V(a_,-.03,NH),V(b_,-.03,NH),V(b_,ND,NH),V(a_,ND,NH)],hexs(C['拱顶']),-up,np.array([(a_,0),(b_,0),(b_,ND),(a_,ND)]));Q=[V(a_,-.03,0),V(b_,-.03,0),V(b_,ND,0),V(a_,ND,0)];quad(ob,'铺石',Q,hexs(C['走道']),up,np.array([(a_,0),(b_,0),(b_,ND),(a_,ND)]));COL.append(np.array(Q)[[0,1,2,0,2,3]])
        quad(ob,'铺石',[V(a-.12,-.12,-.014),V(b+.12,-.12,-.014),V(b+.12,ND,-.014),V(a-.12,ND,-.014)],hexs(C['走道']),up,np.array([(0,0),(2.24,0),(2.24,.92),(0,.92)]))
        for s_,g in((a,1),(b,-1)):
            for h0,h1 in((0,.6),(.6,1.2),(1.2,1.8),(1.8,NH)):quad(ob,'墙板',[V(s_,-.03,h0),V(s_,ND,h0),V(s_,ND,h1),V(s_,-.03,h1)],hexs(C['墙板']),T_*g,np.array([(0,h0),(ND,h0),(ND,h1),(0,h1)]))
            COL.append(np.array([V(s_,0,0),V(s_,ND,0),V(s_,ND,NH),V(s_,0,0),V(s_,ND,NH),V(s_,0,NH)]))
        COL.append(np.array([V(a,ND,0),V(b,ND,0),V(b,ND,NH),V(a,ND,0),V(b,ND,NH),V(a,ND,NH)]))
        z_=slope(c)*(1 if u@T_>0 else -1);exec(NICHE_PY,{**globals(),**locals()})
        mk.TAG[0]='电话牌';sk=c+1.62;_,N2=frame(sk);o2=-N2*e;B_=at_(sk,e*W,2.46);t2=np.cross(up,o2);bx(ob,'漆',B_+o2*.008,t2,up,(.05,.15,.012),IR,.004)
        for q in(-.10,.10):bar(ob,'漆',B_+o2*.01+up*q,B_+o2*.12+up*q,.022,.022,IR,.003)
        bx(ob,'漆',B_+o2*.425,o2,up,(.315,.180,.016),IR,.005)
        for q in(-1,1):sgn(ob,B_+o2*.425+t2*q*.0175,np.cross(up,t2*q),up,.60,.33,(0,0,2,1.1))
        GEAR['凹洞'].append(dict(洞=T.n,离东口=c))
    # ================= 逃生方向牌：两面墙，写到最近出口（洞口或逃生门）多远
    mk.TAG[0]='逃生牌';EX=sorted([0.,LEN]+XS)
    for s in ES:
        for e in(-1,1):
            x0=(row%2)*4*K;y0=(4+row//2)*K;cell=((row%2)*4,4+row//2,4,1);row+=1;dn=int(round(s-max(v for v in EX if v<s-1)));upd=int(round(min(v for v in EX if v>s+1)-s));T_,N_=frame(s);o=-N_*e;u=np.cross(up,o);rp=(u@T_)>0;L,Rr=(dn,upd) if rp else (upd,dn)
            dr.rectangle((x0,y0,x0+4*K-1,y0+K-1),fill=wh);dr.rectangle((x0+14,y0+14,x0+4*K-15,y0+K-15),fill=gr);cx=x0+2*K;dr.rectangle((cx-92,y0+14,cx+92,y0+K-15),fill=wh);man(cx,y0+K//2+2,1.42,gr,1 if Rr<L else -1);arr(x0+150,x0+72,y0+K//2-52,wh);arr(x0+4*K-150,x0+4*K-72,y0+K//2-52,wh)
            dr.text((x0+225,y0+172),f'{L} m',font=FT(92),fill=wh,anchor='mm');dr.text((x0+4*K-225,y0+172),f'{Rr} m',font=FT(92),fill=wh,anchor='mm')
            O=at_(s,e*W,1.62);ob=ob_('牌子',s);bx(ob,'漆',O+o*.018,u,up,(.63,.17,.018),hexs(C['白']),.008);sgn(ob,O+o*.0375,u,up,1.22,.305,cell)
    # ================= 逃生门：穿过中间的石墩，通到另一个洞
    for n_,c in enumerate(XS):
        exec(DOOR_PY,{**globals(),**locals()})
    exec(EQUIP,{**globals(),**locals()})
EQUIP=compile(open('equip.py').read(),'equip.py','exec')

NICHE_PY=compile(open('niche.py').read(),'niche.py','exec');DOOR_PY=compile(open('door.py').read(),'door.py','exec')
