"""空地：把一个地方的地图资料变成「地上长什么」的图。每格 0.5 米。
python3 cover.py <地方的 地图 文件夹> <输出文件夹>
输出 cover.png：R 种类（见 说明.md），G 草高（厘米），B 踩出来的土 0-255，A 255-野花的多少。
"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json,csv,math
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
S=2
def load(d,f):
    p=f'{d}/{f}.geojson'
    return json.load(open(p))['features'] if os.path.exists(p) else []
def polys(g):
    if g['type']=='Polygon':yield g['coordinates']
    elif g['type']=='MultiPolygon':yield from g['coordinates']
    elif g['type']=='GeometryCollection':
        for q in g['geometries']:yield from polys(q)
def lines(g):
    if g['type']=='LineString':yield g['coordinates']
    elif g['type']=='MultiLineString':yield from g['coordinates']
CLASS=dict(garden=1,lawn=1,park=1,pkisle=1,grass_p=1,turf=1,turfgrass=1,mown=1,glade=2,knoll=2,knoll9=2,pasture=2,graze=2,longgrass=2,meadow=2,
 damgrass=2,heathturf=2,terr1=2,terr2=2,terr3=2,jgarden=3,moss=3,mossbed=3,leafbed=3,farm=4,fallow=4,site=4,repair=4,run=4,court_d=5,court=5,yard=5,sandlot=6,sandp=6,spot=5,
 gravel=5,gravelc=5,schoolyard=5,dumpyard=5,bund=2)
def noise(h,w,cell,seed,x0=0,y0=0):
    """跟着世界坐标走的噪声：隔壁两张图在边线上的值一样。cell、x0、y0 都是格数"""
    j=(np.arange(w)+x0)/cell;i=(np.arange(h)+y0)/cell;J,I=np.floor(j).astype(np.int64),np.floor(i).astype(np.int64);u,v=(j-J).astype(np.float32),(i-I).astype(np.float32)
    u,v=u*u*(3-2*u),v*v*(3-2*v)
    a=np.arange(I[0],I[-1]+2);b=np.arange(J[0],J[-1]+2);k=(a[:,None]*73856093)^(b[None]*19349663)^(seed*83492791);k=(k*2654435761)&0xffffffff;k=((k^(k>>15))*2246822519)&0xffffffff
    t=((k^(k>>13))/4294967296).astype(np.float32);I=I-I[0];J=J-J[0]
    row=t[:,J]*(1-u)+t[:,J+1]*u
    return row[I]*(1-v[:,None])+row[I+1]*v[:,None]
_dem=None
def ground(x0,y0,W,H):
    """整个岛的高度图（6 米一格，全图/高度图_16位.png）变成这张图的高度和坡度"""
    global _dem
    if _dem is None:
        Image.MAX_IMAGE_PIXELS=None
        p=os.environ.get('DEM') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../城外/全图/高度图_16位.png')
        _dem=Image.open(p)
    i0,j0=max(0,(y0-3)//6-1),max(0,(x0-3)//6-1);a=np.array(_dem.crop((j0,i0,min(_dem.width,j0+W//S//6+5),min(_dem.height,i0+H//S//6+5)))).astype(np.float32)/50-200
    u=((np.arange(W)+.5)/S+x0-3)/6-j0;v=((np.arange(H)+.5)/S+y0-3)/6-i0
    u=np.clip(u,0,a.shape[1]-1.001);v=np.clip(v,0,a.shape[0]-1.001);j,i=u.astype(int),v.astype(int);fu,fv=(u-j).astype(np.float32),(v-i).astype(np.float32)[:,None]
    r=a[:,j]*(1-fu)+a[:,j+1]*fu;h=r[i]*(1-fv)+r[i+1]*fv
    gy,gx=np.gradient(a,6.);g=np.hypot(gx,gy);return h,g[np.clip(np.rint(v).astype(int),0,a.shape[0]-1)][:,np.clip(np.rint(u).astype(int),0,a.shape[1]-1)]
def build(d,name=None,rect=None):
    import regions
    name=name or os.path.basename(os.path.dirname(os.path.abspath(d)));reg=regions.get(name)
    lots=load(d,'地块');road=load(d,'路面');hs=load(d,'房子');ob=load(d,'小物件');ln=load(d,'线状物');wat=load(d,'水面')
    import re
    if rect:x0,y0,x1,y1=map(int,rect)
    else:
        t=open(f'{d}/先看这里.md',encoding='utf-8').read(); m=re.search(r'x (\d+) 到 (\d+)，y (\d+) 到 (\d+)',t)
        x0,x1,y0,y1=map(int,m.groups())
    W,H=(x1-x0)*S,(y1-y0)*S
    def img():
        i=Image.new('L',(W,H),0);return i,ImageDraw.Draw(i)
    P=lambda r:[((x-x0)*S,(y-y0)*S) for x,y,*_ in r]
    def fill(im,g,v):
        """洞里原来画好的东西要留着（环路中间还有别的路），所以有洞的先画在自己的小遮罩上"""
        dr=ImageDraw.Draw(im)
        for q in polys(g):
            if len(q[0])<3:continue
            p=P(q[0]);holes=[P(h) for h in q[1:] if len(h)>2]
            if not holes:dr.polygon(p,fill=v);continue
            ax=max(0,int(min(c[0] for c in p))-1);ay=max(0,int(min(c[1] for c in p))-1)
            bx=min(W,int(max(c[0] for c in p))+2);by=min(H,int(max(c[1] for c in p))+2)
            if bx<=ax or by<=ay:continue
            m=Image.new('L',(bx-ax,by-ay),0);md=ImageDraw.Draw(m);f=lambda r:[(x-ax,y-ay) for x,y in r]
            md.polygon(f(p),fill=255)
            for h in holes:md.polygon(f(h),fill=0)
            im.paste(v,(ax,ay),m)
    # 种类：先铺没有写的地（7），再照地块由大到小盖上去
    ci=Image.new('L',(W,H),7);cd=ImageDraw.Draw(ci)
    def area(f):
        return sum(abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(q[0],q[0][1:]))) for q in polys(f['geometry']))
    for f in sorted(lots,key=area,reverse=True):
        k=f['properties']['kind']
        if k in('urban','oasis','cloud','mist'):continue
        fill(ci,f['geometry'],CLASS.get(k,0))
    hi,hd=img();ri,rd=img()
    for f in hs:fill(hi,f['geometry'],1)
    for f in road+wat:fill(ri,f['geometry'],1)
    rail=load(d,'铁路')
    if rect:rail=load(os.environ.get('RAIL') or os.path.join(d,'../../全图'),'铁路')
    for f in rail:                                              # 道床上不长草
        for l in lines(f['geometry']):rd.line(P(l),fill=1,width=int(4.4*S))
    cls=np.array(ci);house=np.array(hi)>0;rd_=np.array(ri)>0
    cls[house|rd_]=0
    li,ld=img();ti,td=img()
    for f in ln:
        k=f['properties']['kind']
        if k in('fence','hedge','lowwall','whitewall','mudwall','wall','wall2','stonewall','adobewall'):
            w=max(1,round(f['properties'].get('thick',.3)*S))
            for l in lines(f['geometry']):ld.line(P(l),fill=1,width=w)
        elif k in('brook','ditch','rill','canal','swale','drain'):
            for l in lines(f['geometry']):td.line(P(l),fill=1,width=S*2)
    wall=np.array(li)>0;brook=np.array(ti)>0
    cls[wall|brook]=0
    free=cls>0
    edge=nd.distance_transform_edt(~(house|wall))/S          # 离墙和围栏
    kerb=nd.distance_transform_edt(~rd_)/S if rd_.any() else np.full(cls.shape,99.)
    bank=nd.distance_transform_edt(~brook)/S if brook.any() else np.full(cls.shape,99.)
    n1=noise(H,W,14*S,1,x0*S,y0*S);n2=noise(H,W,5*S,2,x0*S,y0*S);n3=noise(H,W,2*S,3,x0*S,y0*S);patch=.5*n1+.32*n2+.18*n3
    # 踩出来的土：有人用的东西四周一圈，再走最近的路
    wi=Image.new('L',(W,H),0);wd=ImageDraw.Draw(wi)
    use={'bench':1.1,'table':1.7,'tableset':2.,'seat_b':1.,'seat_c':1.,'seat_d':1.2,'washtub':1.1,'stump3':1.4,'cloth':1.2,'cloth_w':1.2,'bgate':1.1,'bstep':1.1,'swing':1.8,'slide':1.6,
         'coop':2.6,'compost':2.6,'bik2':1.,'bikerack':1.4,'barrow':.9,'hive':.7,'goal':2.6,'fire':1.6,'board':1.,'well':1.9,'pump':1.3,'birdt':.5}
    idx=nd.distance_transform_edt(~rd_,return_distances=False,return_indices=True) if rd_.any() else None
    tracks=0
    for f in ob:
        k=f['properties']['kind']
        if k not in use:continue
        x,y=f['geometry']['coordinates'][:2];px,py=(x-x0)*S,(y-y0)*S
        i,j=int(py),int(px)
        if not(2<i<H-2 and 2<j<W-2):continue
        r=use[k]*S;wd.ellipse([px-r,py-r,px+r,py+r],fill=235)
        if idx is not None and kerb[i,j]<(26 if k in('bgate','bstep','coop','well') else 16) and k not in('birdt','hive'):
            a,b=idx[0][i,j],idx[1][i,j];n=int(max(abs(a-i),abs(b-j)))+1
            s=(np.linspace(i,a,n).astype(int),np.linspace(j,b,n).astype(int))
            if not (house|wall)[s].any():
                q=[(px,py)]
                m=(px+b)/2+(n*.09)*math.sin(x),(py+a)/2+(n*.09)*math.cos(y)
                for t_ in np.linspace(.1,1,9):q.append(((1-t_)**2*px+2*t_*(1-t_)*m[0]+t_*t_*b,(1-t_)**2*py+2*t_*(1-t_)*m[1]+t_*t_*a))
                wd.line(q,fill=205,width=2);tracks+=1
    wear=nd.gaussian_filter(np.array(wi).astype(np.float32),.9)
    wear=np.clip(wear*(.65+.7*n3),0,255)
    hgt,slope=ground(x0,y0,W,H)
    if rect:                                                   # 城外：地区范围里留给地区自己的图；沙地和雪地照地面颜色图分
        here=os.path.dirname(os.path.abspath(__file__))
        c=Image.open(os.environ.get('COLOUR') or here+'/../../../城外/全图/地面颜色图.jpg').convert('RGB');k=c.width/28008
        c=np.array(c.crop((int(x0*k),int(y0*k),int(x1*k)+1,int(y1*k)+1)).resize((W,H),Image.BILINEAR)).astype(np.int16)
        q=(cls==7);cls[q&(c[...,0]>c[...,1]+14)&(c[...,1]>c[...,2])]=6;cls[q&(c.min(-1)>214)]=8
        for a,b,p,e in json.load(open(here+'/地区范围.json')).values():
            cls[max(0,(b-y0)*S):max(0,(e-y0)*S),max(0,(a-x0)*S):max(0,(p-x0)*S)]=0
    low=(cls==7)|(cls==2)
    cls[low&(slope>.84)]=0                                     # 陡过 40 度是岩石
    cls[low&(hgt<2.2)&(cls>0)]=6                               # 海边低处是沙
    cls[(cls>0)&(hgt<.9)]=0                                    # 海水和浪打得到的地方
    sand=cls==6
    if reg['kind']!='grass':                                   # 干地和雪地：没有写的地和野地不长一整片草
        cls[(cls==7)|(cls==2)]=6 if reg['kind']=='dry' else 8
        if reg['kind']=='snow':cls[(cls==1)|(cls==3)|(cls==4)|(cls==5)]=8
    # 草高，厘米
    g=np.zeros(cls.shape,np.float32)
    g=np.where(cls==1,5+7*patch,g)
    g=np.where(cls==3,4+6*patch,g)
    g=np.where((cls==2)|(cls==7),10+38*np.clip(patch-.28,0,.5)/.5,g)
    g=np.where(cls==4,np.where(patch>.6,14+20*(patch-.6)/.4,0),g)
    g=np.where(cls==6,np.where((n2*.6+n3*.4>.63)|((edge<1.)&(n3>.55)),16+20*n3,0),g)
    g=np.where(cls==8,np.where((n2*.5+n3*.5>.70)|((edge<.8)&(n3>.62)),14+22*n3,0),g)
    near=np.clip(1-edge/.75,0,1)                              # 墙脚、围栏脚：割不到，长得高
    g=np.where((cls>0)&(cls!=5)&(cls!=6)&(cls!=8),g+near*(14+22*n2),g)
    g=np.where((cls==5)&((edge<.5)|(kerb<.3))&(n3>.52),9+14*n2,g) # 硬地只有边上长
    g=np.where((cls>0)&(cls!=8)&(bank<2.6),np.maximum(g,26+30*n2),g)
    g=np.where((cls>0)&(cls!=5)&(kerb<.45),g*.45,g)           # 路边踩得到，矮
    g*=reg['height']
    g*=1-np.clip(wear/150,0,1)
    fl=np.where((cls==2)|(cls==7),np.clip((n2*.6+n1*.4-.56)*5,0,1),0)+np.where(cls==1,np.clip((n2-.7)*2.4,0,.55),0)
    fl*=1-np.clip(wear/110,0,1)
    out=np.dstack([cls,np.clip(g,0,255),np.where(cls>0,wear,0),255-np.clip(fl*255,0,255)]).astype(np.uint8)
    return dict(slope=slope,hgt=hgt,sand=sand,name=name,reg=reg,out=out,x0=x0,y0=y0,cls=cls,house=house,road=rd_,wall=wall,edge=edge,kerb=kerb,brook=brook,tracks=tracks,ob=ob,lots=lots,W=W,H=H)
if __name__=='__main__':
    # python3 cover.py <地图文件夹或 城外/格子/E4> <输出> [每米几格，默认 2；城外用 1]
    d,o=sys.argv[1:3];S=int(sys.argv[3]) if len(sys.argv)>3 else 2;rect=None;name=None
    g=os.path.join(d,'../../格子.json')
    if os.path.exists(g):
        g=json.load(open(g))['格子'][os.path.basename(os.path.normpath(d))];rect=g['范围'];name='城外'
    r=build(d,name,rect);os.makedirs(o,exist_ok=True)
    Image.fromarray(r['out'],'RGBA').save(o+'/cover.png')
    json.dump({'origin':[r['x0'],r['y0']],'per_metre':S,'size':[r['W'],r['H']],'place':r['name'],'look':r['reg']},open(o+'/cover.json','w'),ensure_ascii=False)
    c=r['cls'];print(r['name'],{k:round((c==k).sum()/S/S) for k in range(9)},'小径',r['tracks'])
