# 长桥镇公共房子的外观：照 公共/spec.json 画；由 chq.py 调用。车站照原来定好的 qiao.station
import random,math
def drawpub(E,s,P,V_):
    face,B,two,qiao=V_['face_'],V_['B'],V_['two'],V_['qiao'];ox,oy=P['org'];x,y=s['位置']['门面正中'];rx,ry=s['位置']['往右'];a=math.atan2(ry,rx);x-=ox;y-=oy;f=E['Fr'](x,y,a,s['位置']['一楼地板海拔']+.05);X=s['外观'];W,Dp=s['宽'],s['深'];hw=W/2;NI=E['NIGHT'];D_=E['dc'](x,y);near=D_<60;mid=D_<160;R=random.Random(s['编号']);T=X['屋顶'];H=T['檐口'];r=T['升高'];rm=T['瓦'];o=T.get('出檐',.3);k=T['形'];gl='glsN' if NI else 'gls0'
    L=X['层'];wm={'草顶':'sto'}.get(k[:2],L[0]['料']);wm='slp' if '枕木' in X['墙料'] and '开着' not in X['墙料'] and '铁柱' not in X['墙料'] else 'wa0' if '白灰' in X['墙料'] else wm
    opn='开着' in X['墙料'] or '没有墙' in X['墙料']
    f.box('sto',-hw-.05,-Dp-.05,-4,hw+.05,.05,0.02 if opn else .5)
    if opn:
        n=max(1,round(W/3.4));'没有墙' in X['墙料'] and '后面' not in X['墙料'] or f.box('slp',-hw,-Dp,0,hw,-Dp+.08,H)
        for i in range(n+1):
            u=-hw+.08+(W-.16)*i/n;[f.cyl('gr',(u,v,0),(u,v,H),.07,6) for v in(-.1,-Dp+.1)]
            if i<n:f.cyl('gr',(u,-.1,H-.5),(u+W/n/3,-.1,H),.04,4)
        if '下半截' in X['墙料']:f.box('sto',-hw,-Dp,0,hw,0,1.1)
        elif s['用途']=='候车棚':
            for q in s['里面'][0]['房间'][0]['家具']:
                if q['东西']!='站台长椅':continue
                u=q['范围'][0]+.9;v=-q['范围'][3];[f.box('gr',u+x_-.03,v,0,u+x_+.03,v+.55,.45) for x_ in(-.7,.7)];[f.box('wd1',u-.9,v+.05+j*.13,.43,u+.9,v+.16+j*.13,.47) for j in range(4)];[f.box('wd1',u-.9,v,.55+j*.13,u+.9,v+.04,.65+j*.13) for j in range(3)]
        elif '木箱' in s['用途']:
            for i in range(int((W-1.2)/1.25)):hh=R.choice([.42,.84,1.26]);u=-hw+.5+i*1.25;f.box('wd1',u,-Dp+.3,0,u+1.05,-Dp+1.0,hh);f.box(R.choice(['arm','brs','lfg']),u+.06,-Dp+.36,hh,u+.99,-Dp+.94,hh+.08)
    else:f.box(wm,-hw,-Dp,.5,hw,0,H)
    e=o
    if k.startswith('蝴蝶'):pass
    elif k=='锯齿':
        n=T['格数']
        for i in range(n):
            a_,b_=-hw+W*i/n,-hw+W*(i+1)/n;two(f,'rf0',[(a_,-Dp-.3,H+r),(a_,.4,H+r),(b_,.4,H+.05),(b_,-Dp-.3,H+.05)]);two(f,gl,[(a_,-Dp,H),(a_,0,H),(a_,0,H+r-.05),(a_,-Dp,H+r-.05)])
            for v,q in((.1,1),(-Dp-.1,-1)):
                two(f,'wa0',[(a_,v-.1*q,H),(b_,v-.1*q,H),(a_,v-.1*q,H+r)])
                for p,g in(((a_,H),(b_,H)),((a_,H),(a_,H+r)),((a_,H+r),(b_,H)),((a_+(b_-a_)/3,H),(a_+(b_-a_)/3,H+r*2/3)),((a_+(b_-a_)*2/3,H),(a_+(b_-a_)*2/3,H+r/3)),((a_,H),(a_+(b_-a_)/3,H+r*2/3)),((a_+(b_-a_)/3,H),(a_+(b_-a_)*2/3,H+r/3))):f.cyl('gr',(p[0],v,p[1]),(g[0],v,g[1]),.09 if p[0]==a_ or g[0]==b_ else .06,4)
    elif k.startswith('平顶'):
        f.box('sto',-hw,-Dp,H,hw,0,H+.06)
        for q in((-hw-.12,-.2,hw+.12,.12),(-hw-.12,-Dp-.12,hw+.12,-Dp+.2),(-hw-.12,-Dp,-hw+.2,0),(hw-.2,-Dp,hw+.12,0)):f.box(wm,q[0]+.1,q[1],H,q[2]-.1,q[3]-.1,H+.4);f.box('cr',q[0],q[1],H+.38,q[2],q[3],H+.5)
    elif k.startswith('两面坡'):
        if T['脊']=='山墙朝街':
            for q in(-1,1):two(f,rm,[(q*(hw+e),-Dp-e,H-e*r/hw+.08),(q*(hw+e),e+.1,H-e*r/hw+.08),(0,e+.1,H+r+.08),(0,-Dp-e,H+r+.08)]);yy=0 if q>0 else -Dp;two(f,wm,[(-hw,yy,H),(hw,yy,H),(0,yy,H+r)])
            f.cyl(rm+'d',(0,-Dp-e,H+r+.12),(0,e+.12,H+r+.12),.1,6);C=[(-hw-.1,e,H+.02),(0,e,H+r),(hw+.1,e,H+.02)];[f.cyl('gr',p,q,.09,4) for p,q in((C[0],C[1]),(C[1],C[2]),(C[0],C[2]))]
        else:
            h2=Dp/2
            for q in(-1,1):two(f,rm,[(-hw-e,-h2+q*(h2+e),H-e*r/h2+.08),(hw+e,-h2+q*(h2+e),H-e*r/h2+.08),(hw+e,-h2,H+r+.08),(-hw-e,-h2,H+r+.08)]);two(f,wm,[(q*hw,0,H),(q*hw,-Dp,H),(q*hw,-h2,H+r)])
            f.cyl(rm+'d',(-hw-e,-h2,H+r+.12),(hw+e,-h2,H+r+.12),.1,6)
            if mid:[f.cyl('gr',(q*(hw+e-.05),-h2,H+r-.9),(q*(hw+e-.05),-h2,H+r),.05,4) for q in(-1,1)]
    elif k.startswith('四面坡') or k.startswith('草顶'):
        g='grs' if k.startswith('草顶') and 'grs' in V_['MATS'] else ('lfg' if k.startswith('草顶') else rm);m=min(hw,Dp/2);c=-Dp/2;ru=max(0,hw-m);rv=max(0,Dp/2-m);z=H-.05;A,B_,C,D=(-hw-e,e),(hw+e,e),(hw+e,-Dp-e),(-hw-e,-Dp-e);p,q=((-ru,c),(ru,c)) if ru else ((0,c+rv),(0,c-rv));zt=H+r
        if ru:F=[(A,B_,q,p),(B_,C,q),(C,D,p,q),(D,A,p)]
        else:F=[(A,B_,p),(B_,C,q,p),(C,D,q),(D,A,p,q)]
        for t in F:two(f,g,[(*w,zt if w in(p,q) else z) for w in t])
        f.box('gr',-hw-e,-Dp-e,H-.14,hw+e,e,H-.02)
    elif k.startswith('一面坡'):two(f,rm,[(-hw-e,-Dp-e,H+.04),(hw+e,-Dp-e,H+.04),(hw+e,e+.1,H+r+.04),(-hw-e,e+.1,H+r+.04)]);opn or (f.box(wm,-hw,-.1,H,hw,0,H+r),[two(f,wm,[(q*hw,-Dp,H),(q*hw,0,H),(q*hw,0,H+r)]) for q in(-1,1)])
    for c in X['烟囱'] or []:f.box('sto',c['u']-.3,-c['v']-.3,H-.4,c['u']+.3,-c['v']+.3,c['顶']-.4);f.cyl('gr',(c['u'],-c['v'],c['顶']-.4),(c['u'],-c['v'],c['顶']),.12,8)
    ED0=ED={'S':lambda t,o:(t,o),'N':lambda t,o:(t,-Dp-o),'W':lambda t,o:(-hw-o,-t),'E':lambda t,o:(hw+o,-t)}
    OUT=X.get('外面的东西',[]);D0={'#3f7f8c':'dr0','#c8553f':'dr1','#d9a441':'dr2','#3f8a78':'gr'}
    for q in OUT:
        n_=q['东西']
        if n_=='漆过的墙脚':
            for m_,w_ in(('S',hw),('N',hw)):
                cut=sorted([(d['中']-d['宽']/2,d['中']+d['宽']/2) for d in X['门'] if d['面']==m_]+[(w['中']-w['宽']/2-.1,w['中']+w['宽']/2+.1) for w in X['窗'] if w['面']==m_ and w['层']==1 and w['底']<.95]);p_=-hw
                for u0,u1 in cut+[(hw,hw)]:
                    if u0-p_>.05:B(f,ED0[m_],D0.get(q['颜色'],'gr'),p_,0,.32,u0,.03,.95);B(f,ED0[m_],'cr',p_,0,.95,u0,.05,1.0)
                    p_=max(p_,u1)
            for m_ in'WE':B(f,ED0[m_],D0.get(q['颜色'],'gr'),0,0,.32,Dp,.03,.95)
        elif n_=='绿铁桥架横梁' and mid:
            z=q['底'];h_=q['高'];n=round(W/1.1);[f.cyl('gr',(-hw,.1,z_),(hw,.1,z_),.06,4) for z_ in(z,z+h_)]
            for i in range(n):u=-hw+W*i/n;v=u+W/n;f.cyl('gr',(u,.1,z),(u,.1,z+h_),.035,4);f.cyl('gr',(u,.1,z if i%2 else z+h_),(v,.1,z+h_ if i%2 else z),.03,4)
        elif n_=='落水管' and mid:f.cyl('gr',(q['中'],.1,.1),(q['中'],.1,H),.06,6)
        elif n_=='双头灯' and mid:qiao.lampd(E,f,q['中'],0,q['底'],near)
        elif n_=='站台长椅' and mid:
            u=q['中'];[f.box('gr',u+x_-.03,.15,0,u+x_+.03,.7,.45) for x_ in(-.7,.7)]
            for j in range(4):f.box('wd1',u-.9,.2+j*.13,.43,u+.9,.31+j*.13,.47)
            for j in range(3):f.box('wd1',u-.9,.12,.55+j*.13,u+.9,.16,.65+j*.13)
        elif n_=='花桶' and mid:u=q['中'];f.cyl('wd1',(u,.5,0),(u,.5,.45),.26,10,.3);[f.ball(R.choice(['lfg','lfh','arm','cl1']),(u+R.uniform(-.15,.15),.5+R.uniform(-.12,.12),.55+R.uniform(0,.14)),.15,.9,7) for _ in range(6)]
    if X.get('招牌') and mid and OUT:
        t=X['招牌']['中'];z=min(H-.9,max(3.35,H-.9)) if len(L)==1 else H-1.0;f.cyl('cr',(t,.0,z),(t,.2,z),.62,28);f.cyl(D0.get(X['门颜色'],'gr'),(t,.0,z),(t,.23,z),.55,28);n_=X['招牌']['样子'];b_=lambda a,c,d,e,m='cr':f.box(m,t+a,.2,z+c,t+d,.26,z+e);ln=lambda a,c,d,e,r_=.035,m='cr':f.cyl(m,(t+a,.25,z+c),(t+d,.25,z+e),r_,6);dk=lambda a,c,r_,m='cr',o_=0:f.cyl(m,(t+a,.2,z+c),(t+a,.26+o_,z+c),r_,20);bg=D0.get(X['门颜色'],'gr')
        if n_=='箱子':b_(-.32,-.25,.32,.2);ln(-.3,.2,.3,-.25,.03,bg);ln(-.3,-.25,.3,.2,.03,bg)
        elif n_=='水滴':dk(0,-.12,.22);two(f,'cr',[(t-.2,.255,z-.04),(t+.2,.255,z-.04),(t,.255,z+.36)])
        elif n_=='提灯':b_(-.17,-.28,.17,.14);b_(-.11,-.2,.11,.07,'cl1');ln(-.2,.17,.2,.17);ln(-.12,.17,0,.36,.025);ln(.12,.17,0,.36,.025)
        elif n_=='轮胎':dk(0,0,.36);dk(0,0,.2,bg,.01);dk(0,0,.08,'cr',.02)
        elif n_=='钥匙':dk(-.2,0,.15);dk(-.2,0,.07,bg,.01);ln(-.07,0,.36,0);ln(.32,0,.32,-.15);ln(.2,0,.2,-.12)
        elif n_=='巴士':b_(-.36,-.16,.36,.24);b_(-.29,.03,.29,.17,bg);dk(-.2,-.18,.08);dk(.2,-.18,.08);ln(0,.02,0,.18,.03)
        elif n_=='闪电':two(f,'cr',[(t+.08,.26,z+.38),(t-.2,.26,z-.04),(t+.0,.26,z-.04)]);two(f,'cr',[(t-.08,.262,z-.38),(t+.2,.262,z+.04),(t-.02,.262,z+.04)])
    for w in X['窗']:
        Pp=ED[w['面']];z=L[w['层']-1]['底']+w['底'];t,ww,hh=w['中'],w['宽'],w['高']
        if w['式'].startswith('店面'):
            B(f,Pp,'gr',t-ww/2-.1,0,z-.12,t+ww/2+.1,.06,z+hh+.12);B(f,Pp,gl,t-ww/2,.05,z,t+ww/2,.09,z+hh);n=max(2,round(ww/.9));[B(f,Pp,'gr',t-ww/2+ww*q/n-.03,.07,z,t-ww/2+ww*q/n+.03,.12,z+hh) for q in range(1,n)];B(f,Pp,'gr',t-ww/2,.07,z+hh*.74,t+ww/2,.12,z+hh*.74+.05)
        else:qiao.window(f,Pp,t,z,ww,hh,NI,R.random()<.6,2 if ww>1.2 else 1)
    DC={'#3f7f8c':'dr0','#c8553f':'dr1','#d9a441':'dr2','#3f8a78':'gr'}
    if opn:X=dict(X,门=[])
    for d in X['门']:
        Pp=ED[d['面']];t=d['中'];q=d['宽']/2;h=d['高'];c=DC.get(X['门颜色'],'gr')
        if d['种'].startswith('卷门'):
            B(f,Pp,'gr',t-q-.16,0,0,t+q+.16,.08,h+.16);B(f,Pp,c if c!='gr' else 'slp',t-q,.05,0,t+q,.12,h*.75);B(f,Pp,gl,t-q,.05,h*.77,t+q,.12,h)
            if mid:[B(f,Pp,'gr',t-q,.11,h*.75*j/7,t+q,.14,h*.75*j/7+.05) for j in range(1,7)]
            continue
        if '通到' in d['种'] or '楼梯' in d['种']:continue
        B(f,Pp,'gr',t-q-.1,0,0,t+q+.1,.05,h+.1);B(f,Pp,c,t-q,.04,0,t+q,.1,h)
        if '玻璃' in d['种']:B(f,Pp,gl,t-q+.13,.06,.85,t+q-.13,.12,h-.13)
        if h>2.2 or '玻璃' in d['种']:qiao.canopy(E,f,t-q-.8,t+q+.8,0,h+.45,1.5,near) if d['面']=='S' else 0
