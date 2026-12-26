# where the trains sleep: yards of parallel tracks off the running line (exec'd at the end of newrails.py)
_dp=rng_(9090);DEPOT={}
def _clr(g,own):
    if not landb(-18).contains(g) or WP.intersects(g.buffer(5)): return False
    if any(r['l'].intersects(g) for r in roads if r['c']!='ghost' and r['l'].distance(g)<1) or any(r['l'].distance(g)<7 for r in rails if r['l'] is not own): return False
    if any(b['g'].intersects(g) for b in blds if b['g'].distance(g)<1) or any(u.intersects(g) for u in RES if u.distance(g)<1): return False
    return True
def depot(name,L_,xy,n,L,R=1500,shed=0,label=1,d='',gap=16,sm=.13,cars=4,col='#8d6a58',keep=None,goods=None,tol=3.2):
    """n tracks of length L beside line L_, near xy. The lead leaves the running line on its tangent, every track leaves the ladder the same way"""
    _rz=next((r for r in rails if r['l'] is L_ and 'vz' in r),None)
    ex=24 if goods else 0;s0=L_.project(Point(xy));best=None;lad=6.2 if n<8 else 4.3;pit=5.2;W=(n-1)*pit
    for s in range(int(max(330,s0-R)),int(min(L_.length-330,s0+R)),24):
        a_,m,b_=[L_.interpolate(s+k*(L/2)) for k in(-1,0,1)];t=math.atan2(b_.y-a_.y,b_.x-a_.x);bow=LineString([a_,b_]).distance(m)
        if bow>9: continue
        if _rz is not None and max(abs(float(np.interp(s+u,_rz['vs'],_rz['vz']))-hz(*L_.interpolate(s+u).coords[0])) for u in(-L/2,-L/4,0,L/4,L/2))>tol: continue
        for sd in(1,-1):
            c=off(m.x,m.y,t,0,sd*(gap+W/2));g=rect(*off(m.x,m.y,t,0,sd*(gap+W/2+ex/2)),L+W*lad*.5+30,W+12+ex,t)
            sl=max(abs(hz(*off(*c,t,u,v))-hz(*off(*c,t,-u,v))) for u in(L/2,L/4) for v in(-W/2,W/2))/L;sv=abs(hz(*off(*c,t,0,-W/2))-hz(*off(*c,t,0,W/2)))/(W+12)
            if sl>sm or sv>sm*1.6: continue
            k=abs(s-s0)/600+bow/16+sl*8+sv*4
            if best is not None and k>=best[0]: continue
            if keep and not keep(*c): continue
            ld=rect(*off(m.x,m.y,t,-(L/2+W*lad/2+30),sd*gap*.6),120,gap*.8,t)
            if not _clr(g,L_): continue
            hs=rect(*off(m.x,m.y,t,L/2+34,sd*(gap+W*.35+11)),28,46,t) if shed else rect(*off(m.x,m.y,t,L/2+26,sd*(gap+W/2)),12,14,t);far=rect(*off(m.x,m.y,t,L*.18,sd*(gap+W/2)),L*.6,W+6,t)
            if L_.distance(hs)<8 or L_.distance(far)<8 or not _clr(hs,None): continue
            best=(k,s,t,sd,g,(m.x,m.y),c)
    if best is None and tol<13: return depot(name,L_,xy,n,L,R*1.15,shed,label,d,gap,sm*1.12,cars,col,keep,goods,tol*1.6)
    if best is None: print('NO DEPOT',name);return None
    _,s,t,sd,g,(mx,my),c=best;F=lambda u,v:off(mx,my,t,u,sd*v);u0=-L/2-10
    ps=[L_.interpolate(s+k) for k in range(int(u0-150),int(u0-60),8)];uv=[]
    lead=[(p.x,p.y) for p in ps]+[F(u0-14,gap*.62),F(u0,gap*.92)];lad_=lambda v:F(u0+(v-gap*.92)*lad,v)
    out=[];q=np.array(lead+[lad_(v) for v in np.arange(gap,gap+W+.1,1.5)]);sp=LineString(q);q=np.array([sp.interpolate(k).coords[0] for k in np.arange(0,sp.length,4)]);q2=ndi.gaussian_filter1d(q,4,axis=0,mode='nearest');q2[:9]=q[:9];LD=LineString(q2)
    for i in range(n):
        v=gap+i*pit;hx=u0+(v-gap*.92)*lad;st=LD.project(Point(F(hx-26,v-26/lad)));bg=[LD.interpolate(k).coords[0] for k in np.arange(max(0,st-16),st+1,4)]
        e=L/2+(12 if i%3==1 else 0)+_dp.uniform(-6,6);co=bg+[F(u,v) for u in np.arange(hx+10,e,8)];sp=LineString(co);z=np.array([sp.interpolate(k).coords[0] for k in np.arange(0,sp.length,4)]);z2=ndi.gaussian_filter1d(z,3,axis=0,mode='nearest');z2[:4]=z[:4]
        rails.append(dict(l=LineString(z2),w=3.4,n=None,sd=1,br=[],tn=[],dep=name));pt('prop' if 0 else 'bollard',*F(e+1.5,v),t,1);out.append((v,hx,e))
        k=min(cars,int((e-hx-50)//20.4));x0=e-10-_dp.uniform(0,14)
        if _dp.random()<.72:
            for j in range(_dp.choice((max(2,k-1),k)) if k>2 else max(1,k)): pt('railcar',*F(x0-j*20.4,v),t,1) if not goods else [pt(goods[0][(i+j)%len(goods[0])],*F(x0-j*20.4-z_,v),t,1) for z_ in(0,15.2) if j<k-1 or not z_]
    rails.append(dict(l=LineString([p for p in LD.coords][:int(LD.project(Point(lad_(gap+W-pit)))/4)+2]),w=3.4,n=None,sd=1,br=[],tn=[],dep=name))
    area('ballast' if 0 else 'yard',affinity.rotate(affinity.translate(blob([(u0-30,-7+gap*.0),(L/2+22,-7),(L/2+24,W+8),(u0+W*lad*.8,W+9),(u0-10,8)],4) if sd>0 else affinity.scale(blob([(u0-30,-7),(L/2+22,-7),(L/2+24,W+8),(u0+W*lad*.8,W+9),(u0-10,8)],4),1,-1,origin=(0,0)),0,0),math.degrees(t),origin=(0,0)) if 0 else Polygon([F(u0-26,gap-6),F(L/2+20,gap-7),F(L/2+21,gap+W+8+ex),F(u0+W*lad*.86,gap+W+8+ex),F(u0+W*lad*.35,gap+W*.55+5)]).buffer(3).buffer(-1),pri=.8)
    if goods:
        v=gap+W+17;bld([(*F(L*.18,v),L*.36,13,t,'gable',col)],'ware',name)['use']=goods[1];bld([(*F(L/2+26,gap+W/2),7,12,t,'gable',col)],'shed')['use']='调车员的小屋'
        [pt('lorry',*F(L*.18-L*.14+q*9,v+10.5),t+1.57*sd,1) for q in range(2+n%3)]
        if goods[2]==1: [pt('cont_'+'brgyw'[(q*3+w_)%5],*F(-L*.36+q*13.4,v-4+w_*3.2),t,1) for q in range(4) for w_ in range(3) if (q*w_+q)%4!=3]
        elif goods[2]==2: [pt('logs',*F(-L*.38+q*8,v-4+w_*6),t+(.0 if w_ else 1.57)) for q in range(6) for w_ in range(2)]
        else: [pt(('crate','barrel','crate','crate')[(q+w_)%4],*F(-L*.34+q*3.6,v-3+w_*3),t) for q in range(10) for w_ in range(2) if (q+2*w_)%5]
    elif shed:                                  # a hall over the inner tracks, the workshop and the men's room beside it
        k=shed;v0=gap+(n-k)*pit-pit/2;w=k*pit;bld([(*F(L/2-46,v0+w/2),84,w+1.5,t,'gable',col)],'ware',name+'检修库',None,2)['use']='车轮在这里磨圆，坏掉的灯在这里换'
        bld([(*F(L/2+34,gap+W*.35),12,26,t,'gable',col)],'house')['use']='司机的休息室，墙上挂着每个人的帽子';bld([(*F(L/2+34,gap+W*.35+24),9,12,t,'flat','#9aa5ad')],'ware')['use']='洗车和加水的机房'
    else: bld([(*F(L/2+26,gap+W/2),7,12,t,'gable',col)],'shed')['use']='调车员的小屋'
    [pt('lamp',*F(u,gap+W+5),t) for u in np.arange(u0+W*lad*.9,L/2,34)]
    G_=unary_union([g,rect(*F(L/2+30,gap+W*.3),36,W+20,t)]);RES.append(G_);OCC.add(G_);DEPOT[name]=(c[0],c[1],n);DPIN.append((mx,my))
    p=F(L/2+44,gap+W*.35);road_index() if 'road_index' in globals() else None
    z=min((r_ for r_ in roads if r_['c'] in('hw','rural','street','lane','main')),key=lambda r_:r_['l'].distance(Point(p)));k_=z['l'].interpolate(z['l'].project(Point(p)))
    if k_.distance(Point(p))<1400:
        try: l=route([(k_.x,k_.y),p],Hq,Cr,.085,420,2.6,.3) if k_.distance(Point(p))>70 else LineString([(k_.x,k_.y),p]);roads.append(dict(c='rural',n=None,l=LineString([(k_.x,k_.y)]+list(l.coords)[1:-1]+[p]),w=4.6,isl=1))
        except Exception as e_: print('depot road',name,e_)
    poi('train',name,*F(0,gap+W/2),d,1 if label<2 else 2);print('depot',name,[round(q) for q in c],'tracks',n,'off by',round(abs(s-s0)));return c
# 初晴: 42 trains in the morning peak, most of them sleep outside 小叶镇
depot('小叶车辆段',_rl('海边线'),(8300,8500),14,390,R=2300,shed=5,label=2,d='初晴的火车大半在这里过夜。凌晨四点，十四条股道的灯一条一条亮起来。',cars=6)
depot('铜栗停车线',_rl('雪山线'),(11150,3700),3,150,R=1500,d='末班车睡在这里，车顶常常积着雪。',sm=.2)
depot('海边停车线',_sea,(6250,10600),4,180,R=1500,d='海风把车厢吹得发白，每个月要重新刷一次漆。')
depot('旧城停车线',_old,(9400,8900),4,170,R=1300,d='沿着老城外的坡停三列车。')
depot('森林停车场',H1,(fx,fy-250),5,190,R=1900,shed=2,d='横贯线和南环线的车都从这里出发。',sm=.17)
depot('绿洲停车场',H3,(wx+700,wy),6,220,R=1900,shed=2,d='每天早上先扫沙，再发车。',col='#c9a878')
depot('长桥停车场',H3,(20700,7560),4,150,R=900,d='过海的车在这里掉头，车上的人下去喝一碗汤。') or depot('长桥停车场',LP9,(21600,7550),4,150,R=900,d='过海的车在这里掉头，车上的人下去喝一碗汤。')
depot('眠风车辆段',LP9,(26100,11300),9,280,R=2600,shed=3,label=2,d='环线的车都在这里睡觉。围栏外面有一张长椅，给喜欢看火车的人坐。',cars=5,keep=lambda x,y:x>25600 and y>10800)
exec(open('/tmp/h/freight.py').read())
