import json,csv,glob,os,math
exec(open('/tmp/x/v6/all6.py').read().split("if __name__=='__main__'")[0])
from shapely import wkt
OUT='/tmp/x/pk/out/数据';os.makedirs(OUT,exist_ok=True)
W=lambda s,v:[round(float(c),3) for c in at(s,v)]
LBL={'lamp':'路灯','round':'圆树','sakura':'樱花','ginkgo':'银杏','bs_town':'候车亭（连长椅）','bench':'长椅','bin':'垃圾桶','bush':'灌木','hedge':'树篱','cgate_g1':'院门（连两边的柱子）','cafeset':'咖啡桌椅','pottedtree':'盆栽树','trestles':'摆货的架子'}
RG=dict(a='14 到 102',b='102 到 262',c='262 到 372',d='372 到 490',e='490 到 600',f='600 到 700',g='700 到 780',h='780 到 850',i='850 到 925',j='925 到 1000',k='1000 到 1070')
rel={};gr={};rng=[];mov=[];sig=[];hed=[];osig=[];seen=set()
for w in 'abcdefghijk':
  g=json.load(open(f'/tmp/x/pk/orig/geo_{w}.json'))['things']
  for x,z,y,*r in g['ground']:
    if r:rel[(x,z)]=r[0]
    else:gr[(x,z)]=y
  os.makedirs(OUT+'/试装清单',exist_ok=True);json.dump({k:g[k] for k in('er','mv','dy','lift','sink','ground','oldsig','sig','nodes','newline') if g.get(k)},open(OUT+f'/试装清单/段_{w}.json','w'))
  for m in json.load(open(f'/tmp/x/v6/move_{w}.json')):
    i,k,s,v,a,b,r=m
    if (i,k) in seen:continue
    seen.add((i,k));o=W(s,v);n=W(a,b) if a is not None else ['','']
    mov.append([i,k,LBL.get(k,k),'搬' if a is not None else '拿掉',*o,*n,w])
  for q in g.get('sig',[]):sig.append(dict(x=q[0],y=q[1],z=q[2],rotation_y=round(q[3],5),款='小叶镇 车行（共用/红绿灯）',段=w))
  for q in g.get('oldsig',[]):osig.append([round(q[0],2),round(q[1],2)])
  for q in g.get('newline',[]):hed.append(dict(段=w,**q))
  EG_=wkt.loads(json.load(open(f'/tmp/x/v6/edge_{w}.json'))['g'])
  for q in getattr(EG_,'geoms',[EG_]):
    if q.geom_type=='Polygon' and q.area>1:rng.append(dict(段=w,离东头=RG[w],外圈=[W(*c) for c in shapely.segmentize(q.exterior,2.).coords[:-1]],洞=[[W(*c) for c in h.coords[:-1]] for h in q.interiors]))
rng.append(dict(段='k',离东头='1069 到 1071.2（西头接边，只拿掉旧路面）',外圈=[W(*c) for c in((1069,-7.9),(1071.2,-7.9),(1071.2,8),(1069,8))],洞=[]))
g=json.load(open('/tmp/g/v/geo_z.json'))['things']   # 东口
for x,z,y in g['ground']:
  if (x,z) not in gr and (x,z) not in rel:gr[(x,z)]=y
json.dump({k:g[k] for k in('er','mv','ground')},open(OUT+'/试装清单/段_z.json','w'))
rng.append(dict(段='z',离东头='0 到 14，加环镇路 Z 7091.5 到 7135',外圈=[[round(c,3) for c in q] for q in g['er'][0]['p']],洞=[]))
g=json.load(open('/tmp/x/v6/geo5b.json'));t=g['things']
parts=unary_union([Polygon([(v[i],v[i+2]),(v[i+3],v[i+5]),(v[i+6],v[i+8])]).buffer(.01) for p in g['parts'] if p['name'] in('road','pave','laneJ','laneL','sq','islpave','step') for v in[p['v']] for i in range(0,len(v),9)]).buffer(.03).buffer(-.03).simplify(.02)
for q in getattr(parts,'geoms',[parts]):
  if q.area>1:rng.append(dict(段='b',离东头='灯火巷、匠人巷、钟楼广场四周',外圈=[[round(c[0],3),round(c[1],3)] for c in q.exterior.coords[:-1]],洞=[[[round(c[0],3),round(c[1],3)] for c in h.coords[:-1]] for h in q.interiors if Polygon(h).area>.2]))
json.dump(dict(说明='新路面、人行道、等候岛盖住的地方，世界坐标 [x,z]。里面旧的路面、人行道、路缘、标线、斑马线、盲道、停车位线、巴士站框、让行三角、排水口都不要再画，只用 part_*.tscn。',块=rng),open(OUT+'/范围.json','w'),ensure_ascii=False)
json.dump(dict(说明='地面（地形）在整数格点上的高度 [x,z,y]，1 米一格。新路面已经自己有高度，这里是它下面和旁边的泥土草地，只在这些点上改。「比现在低多少」那几个点写的是 [x,z,跟原来地面的差]，是小巷 868 的土包。',比现在低多少=[[x,z,d] for (x,z),d in sorted(rel.items()) if (x,z) not in gr],点=[[x,z,y] for (x,z),y in sorted(gr.items())]),open(OUT+'/地面高低.json','w'),ensure_ascii=False)
ex=[]
for q in t['nodes']:ex.append(['','parked_car','停着的车','搬',*q['old'],*[round(c,3) for c in q['new']],'b'])
for q in t['mv']:
  if q[4]<-50:ex.append(['','table','广场里的桌椅、花箱（钟楼那一包也写了）','拿掉',round(q[0],2),round(q[1],2),'','','b'])
LM_=json.load(open('/tmp/x/v6/lamps.json'));LP_=[W(q[5],q[6]) for q in LM_]
far=lambda m:m[1]=='lamp' and min(math.hypot(m[6]-a,m[7]-b) for a,b in LP_)>.6
mov=[(m[:2]+['巷子里的路灯']+m[3:] if m[1]=='lamp' else m) for m in mov if m[1]!='lamp' or far(m)]
for s_,v_ in((870.9,2.9),(969.8,3.4)):mov.append(['','flowerbed','压在车道上的圆花坛，连里面的花和树坑','拿掉',*W(s_,v_),'','','i' if s_<900 else 'j'])
mov+=ex
mov+=[['','island_end','环镇路斑马线（Z 7127.4）安全岛北头的矮柱（矮台在 part_z 里）','搬，往西 0.5 米',9286.05,7124.7,9285.55,7124.7,'z'],['','island_end','同上，南头','搬，往西 0.5 米',9285.9,7129.7,9285.4,7129.7,'z'],['','signal','环镇路斑马线东边的红绿灯（小叶车站第 5 版也写了，只搬一次）','搬',9292.9,7125.0,9290.45,7125.0,'z']]
with open(OUT+'/搬和拿掉.csv','w',encoding='utf-8-sig',newline='') as f:
  c=csv.writer(f);c.writerow(['种类','是什么','怎样','旧x','旧z','新x','新z','段']);c.writerows([m[1:] for m in mov])
LM_=json.load(open('/tmp/x/v6/lamps.json'))
with open(OUT+'/路灯.csv','w',encoding='utf-8-sig',newline='') as f:
  c=csv.writer(f);c.writerow(['编号','怎样','x','z','离东头','离中线（北为正）','旁边能走几米']);
  for q in LM_:c.writerow([q[0],q[4],*W(q[5],q[6]),q[5],q[6],'' if q[10]==-1 else q[10]])
json.dump(dict(新=sig,旧的拿掉=osig),open(OUT+'/红绿灯.json','w'),ensure_ascii=False,indent=1)
json.dump(dict(说明='这些树篱照新线重种，模型已经在 part_*.tscn 的 newhedge 里；旧的同一条拿掉。',线=hed),open(OUT+'/重种的树篱.json','w'),ensure_ascii=False)
import collections;print('范围',len(rng),'地面',len(gr),'搬拿',collections.Counter((m[2],m[3]) for m in mov),'灯',len(LM_),collections.Counter(q[4] for q in LM_),'红绿灯',len(sig),len(osig),'篱',len(hed))
