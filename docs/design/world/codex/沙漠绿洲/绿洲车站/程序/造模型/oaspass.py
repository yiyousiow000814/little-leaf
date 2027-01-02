# 绿洲车站整座走一圈补的细节：穿堂、正面和背面的墙、井、门边的图案牌和灯。由 oasin.py 最后执行
# ---- 穿堂
PF=mesh('pfine');zi0,zi1=1.05,7.45
for s in(-1,1):          # 东西两面墙：墙裙、墙头花砖、线脚
    p=(lambda u,h,t,s=s:np.array([s*(9.02-t),h,u],float));ex=[(4.25-1.22,4.25+1.22)] if s>0 else [(2.42,5.08)];u0=zi0
    pd=(lambda u,h,t,s=s:np.array([s*(9.02-.072-t),h,u],float));p=(lambda u,h,t,s=s:np.array([s*(9.02-.024-t),h,u],float))
    for a,b in ex+[(zi1,0)]:dado(PF,pd,u0,a,.0,.92,.18,.14);u0=b
    tband(PF,p,zi0,zi1,5.44,.20,.006);mould(PF,p,zi0,zi1,5.66,CORN,ADC*1.06,1.6);mould(PF,p,zi0,zi1,5.40,CAPM,ADC*1.06,.6)
for z,o in((zi1,-1),(zi0,1)):          # 两排拱的里面：柱子上的墙裙
    p=(lambda u,h,t,z=z,o=o:np.array([u,h,z+o*t],float));E_=[-9.02]+[v for c,w in((-5.4,3.1),(0.,3.9),(5.4,3.1)) for v in(c-w/2-.20,c+w/2+.20)]+[9.02]
    for a,b in zip(E_[::2],E_[1::2]):dado(PF,p,a,b,.0,.92,.18,.14);b-a>.5 and wlamp(T_,G,p,(a+b)/2,2.55,.85)
    tband(PF,p,-9.02,9.02,5.44,.20,.006);mould(PF,p,-9.02,9.02,5.66,CORN,ADC*1.06,1.6);mould(PF,p,-9.02,9.02,5.40,CAPM,ADC*1.06,.6);[starround(PF,p,c,4.62,.26) for c in(-2.83,2.83)]
r=fborder(IFF,-8.55,8.55,1.95,7.05,.0118);ib=np.linspace(r[0],r[1],4)          # 地上三块花砖毯
for a,b in zip(ib,ib[1:]):
    octfloor(IFF,a+(.06 if a>r[0]+.1 else 0),b-(.06 if b<r[1]-.1 else 0),r[2],r[3],.0122,.36,KC['sand']*.99);medal(IFF,(a+b)/2,(r[2]+r[3])/2,1.02,.0125);b<r[1]-.1 and fstrip(IFF,b-.06,b+.06,r[2],r[3],.0122,KC['deep'])
for x in(-5.4,0.,5.4):lantern(WD,G,x,3.95,4.5,HH-.16,2.1)
# 喝水的地方：拱形花砖、石头水槽、三个铜龙头、一块水滴牌
p=lambda u,h,t:np.array([-8.98+t,h,u],float);trim(PF,p,lambda e:archl(3.75,2.3,.90,1.95,e),.17,ADC*1.06);starpanel(PF,p,3.75,2.3,.90,1.95,.23,.006)
W.box((.50,.80,2.5),(-8.73,.40,3.75),ADC*1.04,.2,.03);q=lambda u,h,t:np.array([-8.48+t,h,u],float);mould(PF,q,2.5,5.0,0,SKIRT,KC['deep'],.9);tband(PF,q,2.5,5.0,.30,.25,.006);mould(PF,q,2.5,5.0,.25,CAPM,ADC*1.06,.7);mould(PF,q,2.5,5.0,.57,CAPM,ADC*1.06,.7)
for a,b,c,d in((-8.98,-8.42,2.45,2.60),(-8.98,-8.42,4.90,5.05),(-8.56,-8.42,2.60,4.90),(-8.98,-8.90,2.60,4.90)):W.box((b-a,.14,d-c),((a+b)/2,.85,(c+d)/2),lkit.STONE*1.05,.2,.02)
GL.quad([(-8.92,.865,2.6),(-8.54,.865,2.6),(-8.54,.865,4.9),(-8.92,.865,4.9)],col('#7fc0c6'),0.,UP)
fan(PF,p,[(2.62,1.16),(4.88,1.16),(4.88,1.44),(2.62,1.44)],.012,KC['cream'],.2);[mould(PF,p,2.62,4.88,h_,CAPM,ADC*1.06,.4) for h_ in(1.15,1.44)]
for u in(3.0,3.75,4.5):T_.tube([p(u,1.30,.0),p(u,1.30,.03)],.045,COP,0.,16);T_.tube([p(u,1.30,.02),p(u,1.33,.12),p(u,1.32,.20),p(u,1.26,.235),p(u,1.20,.24)],.017,COP,0.,10);T_.tube([p(u,1.335,.08),p(u,1.40,.08)],.008,COP,0.,8);T_.tube([p(u-.04,1.40,.08),p(u+.04,1.40,.08)],.010,COP,0.,8)
roundel(Loc((-8.98,1.95,5.62),90,T_),.17,'drop',COP,KC['cream'],'#2f6f7c',.62)
# ---- 外面：墙头一条花砖，墙脚拼砖，门边的灯和图案牌
def rows(x0,x1,z0,z1,y,e,c,sides='SNEW'):
    for k,(a,b,f_) in dict(S=(x0+.34,x1-.34,lambda u,h,t:np.array([u,h,z1+t],float)),N=(x0+.34,x1-.34,lambda u,h,t:np.array([u,h,z0-t],float)),E=(z0+.34,z1-.34,lambda u,h,t:np.array([x0-t,h,u],float)),W=(z0+.34,z1-.34,lambda u,h,t:np.array([x1+t,h,u],float))).items():
        if k in sides:tband(WFI,f_,a,b,y,e,.008);mould(WFI,f_,a,b,y-.060,CAPM,c,.85);mould(WFI,f_,a,b,y+e+.006,CAPM,c,.85)
rows(9.,25.,1.,13.,H_+.16,.22,ADC*1.03,'SNW');rows(-25.,-9.,1.,13.,H_+.16,.22,ADC*1.03,'SNE');rows(-9.2,9.2,.5,8.,HH+.16,.24,ADC*1.06,'SN')
for s in(1,-1):
    for z,o in((13.,1),(1.,-1)):
        f_=(lambda u,h,t,z=z,o=o:np.array([u,h,z+o*(.05+t)],float));u0=min(s*9.,s*25.)+.36;u1=max(s*9.,s*25.)-.36;dado(WFI,f_,u0,s*17-1.16,.0,.84,.20,.14);dado(WFI,f_,s*17+1.16,u1,.0,.84,.20,.14);g_=(lambda u,h,t,z=z,o=o:np.array([u,h,z+o*t],float))
        for q in(-1,1):wlamp(T_,G,g_,s*17+q*1.62,2.10,.85)
        for c in(12.2,21.8):mould(WFI,g_,s*c-.625-.25,s*c+.625+.25,.895,CAPM,ADC*1.05,1.2)
        roundel(Loc((s*17+2.30*(1 if o>0 else -1),1.78,z+o*.0),0 if o>0 else 180,T_),.21,'seat' if s>0 else 'ticket',COP,KC['cream'],'#2f6f7c',.60)
for z,o in((8.,1),(.5,-1)):
    f_=(lambda u,h,t,z=z,o=o:np.array([u,h,z+o*t],float));[starround(WFI,f_,c,4.66,.30,fr=ADC*1.06) for c in(-2.83,2.83)];[wlamp(T_,G,f_,c,2.60,1.0) for c in(-2.83,2.83)]
    for a,b in((-9.0,-5.4-1.55-.20),(-5.4+1.55+.20,-1.95-.20),(1.95+.20,5.4-1.55-.20),(5.4+1.55+.20,9.0)):dado(WFI,(lambda u,h,t,z=z,o=o:np.array([u,h,z+o*(.05+t)],float)),a,b,.0,.84,.20,.14)
# 井圈外面一圈花砖
RB=1.06;p=lambda u,h,t:np.array([(RB+t)*math.sin(u/RB),h,12.+(RB+t)*math.cos(u/RB)],float);tband(WFI,p,0,2*PI*RB,.60,.205,.010);[WFI.tube([p(u,h,.010) for u in np.linspace(0,2*PI*RB,49)],.016,ADC*1.05,.2,6,False) for h in(.585,.82)]
# 屋里：墙灯和寄物柜上的图案牌、充电台的图案
for s in(1,-1):
    for z,o in((12.58,-1),(1.42,1)):
        f_=(lambda u,h,t,z=z,o=o:np.array([u,h,z+o*t],float))
        for c in(14.55,19.45):
            if s<0 and c<15:continue
            wlamp(IH_,G,f_,s*c,2.20,.85);trim(IFN,f_,lambda e,c=c:archl(s*c,1.25,.885,2.28,e),.12,CEI,.0,.014,.12);fan(IFN,f_,archl(s*c,1.25,.885,2.28),.003,WIC*.965,.2);starround(IFN,f_,s*c,3.40,.20,fr=CEI)
plate(Loc((-14.35,2.34,1.42),0,IH_),.56,.50,('bag',),OW,CREAM,'#2f6f7c',.72);icon(Loc((12.2,.0,12.58),180,IH_),'plug',-.15,1.06,.16,.004,BLU,CEI)
PLT=mesh('inplate')
for (x,z,a,L) in((13.95,12.58,180,0),(20.0,1.42,0,1),(-19.95,1.42,0,2)) if 0 else ():pass
