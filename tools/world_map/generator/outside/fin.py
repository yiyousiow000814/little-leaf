import json,os,shutil,glob,collections,math,re
exec(open('/tmp/cw/bridges.py').read())
from PIL import ImageDraw,ImageFont
O='/tmp/cw/out/城外/';A=O+'全图/';dump=lambda o,f:json.dump(o,open(f,'w'),ensure_ascii=False,separators=(',',':'))
VER=open('/tmp/x/live_version.txt').read().strip()
for f in('高度图_16位.png','水面高度图_16位.png','海岸线.geojson','水面.geojson','河湖水面高度.json','铁路.geojson','桥和隧道.geojson','道路.geojson','道路高度.json','高速.json','圆环.json','跨海铁路救援.json','电力.json','地名.geojson','地标和店铺.geojson','过马路设施.json','限速牌.json','码头.json','失传的魔法.json'): shutil.copyfile(G+f,A+f)
shutil.copyfile(G+'land.jpg',A+'地面颜色图.jpg');shutil.copyfile(G+'sea.jpg',A+'海水颜色图.jpg')
sg=[{k:v for k,v in q.items() if k!='股道'} for q in LV['铁路分段']]
dump({**{k:v for k,v in LV.items() if k!='铁路分段'},'铁路分段':sg},A+'铁路高度.json')
d=json.load(open('/tmp/cw/br.json'));V='单位米，角度是度，0 指向 x 正方向，顺时针变大（y 向下）。地图版本 '+VER
_l=LineString(J('高速.json')['中线']);hwp=lambda s:[round(v,1) for v in _l.interpolate(s+8).coords[0]]
low=[]
def lows(L,k):
    for q in L:
        for i,s in enumerate(q['跨']):
            if s.get('净高',9)<4.5: low.append({'桥':q['编号'],'线':q.get('线','高速'),'第几跨':i+1,'净高':s['净高'],'下面':s['下面'],'大概在':q['墩'][min(i,len(q['墩'])-1)][:2] if q['墩'] else (q['起点'] if '起点' in q else hwp(q['从']))[:2]})
lows(d['rail'],0);lows(d['hwb'],1)
for q in d['rb']:
    if q.get('最小高差',9)<5.6: low.append({'桥':q['编号'],'线':q['路'],'路面高差':q['最小高差'],'下面':q['下面'],'大概在':q['两头'][0][:2]})
low=[q for q in low if not(q['下面'] and all(u in('步道','小径','窄巷','台阶') for u in q['下面']) and q.get('净高',q.get('路面高差',0))>=3)]
dump({'说明':V+'。一条线一座桥只做一次，几条线共用的铁轨写在最长的那条线下面。墩的每一项是 [x, y, 桥的方向, 轨面高, 地面或海底高, 水面高（在水里才有）]。跨从起点数起，第一跨是起点到第一个墩。轨面到底面是轨面往下到桥底。','铁路桥':d['rail']},A+'铁路桥.json')
dump({'说明':V+'。洞口「朝外的方向」是火车开出来的方向。「里面8米处山坡高」低过轨面高加 7 米的，照说明把洞口往外接。','铁路隧道':d['tun'],'公路隧道':d['rt'],'高速隧道':d['hwt']},A+'隧道.json')
dump({'说明':V+'。「从」和「到」是沿 高速.json 中线量的米数。墩的每一项是 [x, y, 方向, 路面高, 地面高, 水面高（在水里才有）]，两根柱子站在中线两边。','高架':d['hwb'],'大桥':d['big']},A+'高速桥.json')
dump({'说明':V+'。只写 57 个地方范围以外的公路桥和小路桥。','桥':d['rb']},A+'城外公路桥.json')
dump({'说明':'桥下面太矮，等地图改高度。桥墩先照表做，这几跨先不要放限高牌，也不要自己改高度。','处':low},A+'桥下太矮_等地图改.json');print('low',len(low),low)
info=json.load(open('/tmp/cw/info.json'))
from shapely.ops import unary_union
RG=[(r['地区'],unary_union([Polygon(p).buffer(0) for p in r['边界']])) for r in J('地区和解锁.json')['地区'] if r['地区']!='忘归谷'];TH={n:0 for n in info}
OR=[('横贯线',1),('眠风环线',1),('雪山线',1),('海边线',1),('旧城线',1),('南环线',1),('半岛线',1),('北岸线',1)]
seq=['E4'];tile=lambda x,y:chr(65+int(x//2004))+str(int(y//2004)+1)
for n,_ in OR:
    L=[q for q in sg if q['线']==n and len(q['线形'])>1];L=sorted(L,key=lambda q:q['起'])
    T=[]
    for q in L:
        for p in q['线形']:
            t=tile(*p[:2])
            if t not in T: T.append(t)
    if n=='横贯线': T=[t for t in T if t>='E'] + [t for t in T if t<'E'][::-1]
    seq+=[t for t in T if t in info and t not in seq and info[t]['铁路米']>5]
rest=[t for t in info if t not in seq];pos=lambda t:(ord(t[0]),int(t[1])*1.0);done=list(seq)
while rest: t=min(rest,key=lambda t:min(math.dist(pos(t),pos(u)) for u in done));done.append(t);rest.remove(t)
rows=[]
for i,t in enumerate(done,1):
    v=info[t];B=box(*v['范围']);r=max(RG,key=lambda r:r[1].intersection(B).area);a=r[1].intersection(B).area;rg=sorted([(q[1].intersection(B).area,q[0]) for q in RG],reverse=True);rg='、'.join(n for s,n in rg[:2] if s>2e5) or '海上'
    v['次序']=i;v['属于']=rg;rows.append(f"| {i} | [{t}](格子/{t}/) | {rg} | {v['铁路米'] or ''} | {v['城外的陆地平方公里'] or ''} | {v['野树'] or ''} | {'、'.join(v['里面的地区'])} |")
dump({'说明':'每格 2004 米见方，字母是列（A 从 x = 0 开始），数字是行（1 从 y = 0 开始）。','格子':info},O+'格子.json')
# picture of the whole
I=Image.open(G+'land.jpg').convert('RGB');s=I.size[0]/28008;S2=Image.open(G+'sea.jpg').convert('RGB').resize(I.size)
M_=Image.new('L',I.size,0);dr=ImageDraw.Draw(M_)
for q in J('海岸线.geojson')['features']:
    for j,rr in enumerate(q['geometry']['coordinates']): dr.polygon([(x*s,y*s) for x,y in rr],fill=0 if j else 255)
I=Image.composite(I,S2,M_);D=ImageDraw.Draw(I,'RGBA');ft=lambda z:ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',z)
for k,f in FR.items(): x0,y0,x1,y1=[v*s for v in f.bounds];D.rectangle((x0,y0,x1,y1),fill=(255,250,235,150),outline=(120,70,40,255),width=4)
D.line([(x*s,y*s) for x,y in Z] if False else [(p[0]*s,p[1]*s) for p in J('高速.json')['中线']],fill=(224,120,40,255),width=9)
C={'地面':(60,50,48),'路堤':(60,50,48),'路堑':(60,50,48),'高架':(200,60,50),'跨河桥':(200,60,50),'跨海桥':(200,60,50),'隧道':(110,90,170),'水下隧道':(110,90,170)}
for q in sg:
    if len(q['线形'])>1: D.line([(p[0]*s,p[1]*s) for p in q['线形']],fill=C[q['类型']]+(255,),width=11 if q['图层'] else 7)
for t,v in info.items(): x0,y0,x1,y1=[u*s for u in v['范围']];D.rectangle((x0,y0,x1,y1),outline=(255,255,255,200),width=3);D.text((x0+12,y0+6),t,font=ft(64),fill=(255,255,255,255),stroke_width=5,stroke_fill=(50,40,40,255))
for k,f in FR.items(): x0,y0,x1,y1=[v*s for v in f.bounds];D.text(((x0+x1)/2,(y0+y1)/2),k,font=ft(40),fill=(70,40,20,255),stroke_width=5,stroke_fill=(255,250,235,255),anchor='mm')
D.rectangle((3300,2590,4640,2910),fill=(251,246,234,235))
for j,(c,t) in enumerate([((60,50,48),'铁轨在地面'),((200,60,50),'铁轨在桥上'),((110,90,170),'铁轨在隧道里'),((224,120,40),'高速'),((255,250,235),'已经有资料的 57 个地方')]): x=3340+(j%2)*560;y=2620+(j//2)*95;D.rectangle((x,y+12,x+70,y+48),fill=c+(255,),outline=(120,70,40,255),width=3);D.text((x+90,y),t,font=ft(44),fill=(60,50,48,255))
I.resize((3112,1956)).save(O+'图/总图.jpg',quality=86) if os.path.isdir(O+'图') else (os.makedirs(O+'图'),I.resize((3112,1956)).save(O+'图/总图.jpg',quality=86))
Image.open('/tmp/cw/sheet.png').convert('RGB').save(O+'图/铁轨桥和隧道的样子.jpg',quality=90)
H=[];HT=J('房子高度.json')
for f in sorted(glob.glob(O+'格子/*/房子.geojson')):
    for q in json.load(open(f))['features']: p=q['properties'];H.append((f.split('/')[-2],p))
V2=collections.Counter(p.get('place') for _,p in H);print(V2.most_common(12))
dump([[t,p['id'],p.get('kind'),p.get('name'),p.get('place')] for t,p in H],'/tmp/cw/houses_out.json')
open('/tmp/cw/rows.md','w').write('\n'.join(rows));dump(dict(n=len(info),trees=sum(v['野树'] for v in info.values()),rail=sum(v['铁路米'] for v in info.values()),land=sum(v['城外的陆地平方公里'] for v in info.values()),h=len(H),rb=len(d['rail']),hw=len(d['hwb']),rd=len(d['rb']),tn=len(d['tun'])),'/tmp/cw/n.json');print(open('/tmp/cw/n.json').read());print('\n'.join(rows[:8]))
