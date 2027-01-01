def grassy(E):
    r=np.random.RandomState(7);cx,cy=E['cam'][:2];tx,ty=E['tgt'][:2];a0=math.atan2(ty-cy,tx-cx);D0=90 if V_!='月台' else 60
    n=260000 if V_!='月台' else 120000;d=(r.rand(n)**.62)*D0+2;a=a0+r.uniform(-.75,.75,n);x=cx+np.cos(a)*d;y=cy+np.sin(a)*d
    q=np.sin(x*.55+2*np.sin(y*.31))*np.sin(y*.48+1.3*np.sin(x*.27))+.5*np.sin(x*1.7+y*1.1)
    im=E['rp'].draw(E['R'],2,(-120+9333,-150+7115,120+9333,170+7115),'#00ff00',{},houses=False,objs=False,lines=False)[0];im=np.asarray(im.convert('RGB'))
    i=((x+120)*2).astype(int).clip(0,im.shape[1]-1);j=((y+150)*2).astype(int).clip(0,im.shape[0]-1);iq=im[j,i].astype(int);ok=((iq[:,1]-iq[:,0]>150)&(iq[:,1]-iq[:,2]>150)|((y<-58)&(x>-22)&(x<42))|((y>93)&(x>-13)&(x<24)))&~((x>-23)&(x<8)&(y>-56)&(y<91))&~((x>-54)&(x<-20)&(y>-44)&(y<44))&(np.abs(x-19)>3.3)&~((x>20.8)&(x<40)&(np.abs(y)<40))&~((x>-36.5)&(x<-21)&(np.abs(y)<38.5))&(np.abs(x+8)>3.3)&(np.abs(x-8.55)>3.3)&(q>r.uniform(-1.1,.9,n))
    x,y=x[ok],y[ok];Z=E['Gs'];from scipy.ndimage import map_coordinates as mc
    z=mc(Z,[(y+7115)/6-.5-E['hy'],(x+9333)/6-.5-E['hx']],order=1,mode='nearest');z=CUTZ(x,y,z);P=np.stack([x,y,z-.02],1);D=np.hypot(x-cx,y-cy)
    m=E['mat'];m('lga','#a9cb6c',var=0);m('lgb','#c3da83',var=0);m('lgc','#8fb95f',var=0);m('lgw','#fffaf0',var=0);m('lgp','#ffd0dc',var=0);m('lgy','#ffe08a',var=0)
    c=r.rand(len(P))
    for k,(a_,b_) in {'lga':(0,.45),'lgb':(.45,.75),'lgc':(.75,1)}.items():s=(c>=a_)&(c<b_);anime.blades(k,P[s],.30,.022,.4,3)
    fl=np.sin(x*.21+1)*np.sin(y*.26)>.35;s=fl&(r.rand(len(P))<.10)
    for k,o in(('lgw',0),('lgp',1),('lgy',2)):
        for p in P[s][o::3]:
            w=.045;zz=p[2]+.30;E['face'](k,[(p[0]-w,p[1],zz),(p[0],p[1]-w,zz+.01),(p[0]+w,p[1],zz),(p[0],p[1]+w,zz+.01)])

