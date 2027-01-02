# 给整平那条线：站前街会换掉的地面范围，和范围边上的高度
import json
exec(open('/tmp/x/v6/all6.py').read().split("if __name__=='__main__'")[0])
import shapely;from shapely.ops import unary_union
from shapely import wkt
from scipy.spatial import cKDTree
Cc=lambda g:getattr(g,'geoms',[g])
Z5=unary_union([box(172,-80,262,-8.05),box(172,8.05,216,40)]);G=[];V=[]
for w in 'abcdefghijk':
  e=json.load(open(f'edge_{w}.json'));g=wkt.loads(e['g']);G.append(g.difference(Z5) if w=='b' else g)
  for p in json.load(open(f'/tmp/g/v/geo_{w}.json'))['parts']:
    if p['name'] in('pave','road','bay','curb') or p['name'].startswith('lane'):V.append(np.array(p['v'],float).reshape(-1,3))
T=[]
for p in json.load(open('geo5b.json'))['parts']:
  if p['name'] in('pave','road','bay','curb') or p['name'].startswith('lane'):T.append(np.array(p['v'],float).reshape(-1,3,3))
T=np.concatenate(T);tr=shapely.polygons(T[:,:,[0,2]]);tr=tr[shapely.area(tr)>1e-4]
V5=unary_union(shapely.buffer(tr,.02)).buffer(.1).buffer(-.12).difference(shapely.transform(shapely.segmentize(box(216,-80,300,-12.35),1.),atA)).buffer(-.3).buffer(.3)
G.append(unary_union([shapely.union_all([g.buffer(0) for _,g in ROAD0+PAV0 if g.intersects(box(860,33,877,45.7))]).intersection(box(860,33,877,43.9)),box(862.6,43.5,874.9,45.7)]).buffer(.05).buffer(-.05))
F=unary_union([shapely.transform(shapely.segmentize(unary_union(G),1.5),atA),V5]).buffer(.12,join_style=2).buffer(-.12,join_style=2)
V=np.concatenate(V);K=cKDTree(V[:,[0,2]]);out=[]
for g in sorted([g for g in Cc(F) if g.area>8],key=lambda g:-g.area):
  g=g.simplify(.02);r=g.exterior;pts=[r.interpolate(d) for d in np.arange(0,r.length,1.)];q=np.array([[p.x,p.y] for p in pts]);d,i=K.query(q,k=4)
  E=[[round(float(a),2),round(float(max(V[j,1] for j,dd in zip(ii,di) if dd<=max(.25,di[0]+.05))),3),round(float(b),2)] for (a,b),di,ii in zip(q,d,i)]
  for p in E:
    s,v=sv((p[0],p[2]))
    if v>9 and 858<s<884:       # 小巷868：削掉旧土包，从街边匀匀地升到 z=7050（离中线 45.7 米）的 64.5
      w=min(1,(884-s)/8);p[1]=round(float(p[1]*(1-w)+w*(61.1+(64.5-61.1)*min(1,(v-9)/36.7))),3)
  out.append({'范围':[[round(x,2),round(y,2)] for x,y in r.coords[:-1]],'里面的洞':[[[round(x,2),round(y,2)] for x,y in h.coords[:-1]] for h in g.interiors if Polygon(h).area>2],'边上的高度':E});print(round(g.area),len(E),'离最近的顶点最远',round(float(d[:,0].max()),2),[len(out[-1]['里面的洞'])])
import os;D='/mnt/project-files/story/整平的地/对接/';os.makedirs(D,exist_ok=True)
J=dict(说明='站前街整条街（小叶镇）会换掉的地面。坐标 x、z 是地图坐标，y 是高度（米）。高度是做完以后那里的表面：人行道边就是人行道面，巷子里面那一头是路面。街的西头跟横路的旧路面接平。巷子最里面一头贴着旧路面（高约两厘米），那一头以外照原来。钟楼广场看 钟楼广场_地面/广场地面.json。',
 版本='第六版，用户 2027-01-02 17:14 点头；19:40 更正：离东头 840 米以西的旧地高拿错过，已重算；人行道改成门口平、两家中间才斜。',
 还会变='小巷868（离东头 850 到 882 米、北边）的路画到 z=7050，从街边 61.1 匀匀升到 64.5（约 9%），旧土包由整平那条线削掉。其他地方只会有几厘米的小改。',
 巷子改到离大街中线几米=dict([(l.split("'")[1],0) for l in []]),块=out)
import re
FL_=[]
for s_,g_,h_,k_ in json.load(open('/tmp/x/v6/flats.json')):
  p_=at(s_,g_*11.);y_=V[K.query([p_[0],p_[1]],k=1)[1],1];a_,b_=at(s_-h_,g_*11.),at(s_+h_,g_*11.)
  FL_.append(dict(种类='门口，全平' if k_==0 else '车道口，最多斜 2%',从=[round(float(c),2) for c in a_],到=[round(float(c),2) for c in b_],人行道高=round(float(y_),3)))
J['门口平段']=FL_
q={}
for w in 'acefghijk':
  for n,t,_ in re.findall(r"\('(.+?)', (?:np\.float64\()?([\d.]+)\)?, (?:np\.float64\()?([\d.]+)",open(f'log_{w}.txt').read().split('坡')[-1]):q[n]=float(t)
q['小巷868']=45.7;q['匠人巷']=31;q['灯火巷']=round(float(-min(shapely.transform(g,svA).bounds[1] for g in Cc(V5) if g.area>50)),1);J['巷子改到离大街中线几米']=q;print(q)
json.dump(J,open(D+'站前街线.json','w'),ensure_ascii=False)
from PIL import Image,ImageDraw
A_=np.concatenate([np.array(o['边上的高度']) for o in out]);x0,y0=A_[:,0].min()-5,A_[:,2].min()-5;im=Image.new('RGB',(2200,int((A_[:,2].max()-y0+5)*2)),'white');d=ImageDraw.Draw(im)
for o in out:
  e=np.array(o['边上的高度']);h=e[:,1];df=np.abs(np.diff(h));print('相邻两点最大高差',round(float(df.max()),2),[[round(float(t)) for t in svA([[e[i,0],e[i,2]]])[0]]+[round(float(df[i]),2)] for i in np.where(df>.35)[0]][:20])
  for a,b,c in e:t=(b-A_[:,1].min())/(np.ptp(A_[:,1]));x,y=(a-x0)*1.95,(c-y0)*1.95;d.ellipse((x-2,y-2,x+2,y+2),fill=(int(255*t),80,int(255*(1-t))))
im.save('edge.png')
