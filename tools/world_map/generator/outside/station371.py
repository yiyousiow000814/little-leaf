import json,math,pickle,numpy as np
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
G='/tmp/h/gamedata/房子高度.json';O=json.load(open(G));F=O['房子']
D={q['编号']:q for q in json.load(open('/mnt/project-files/story/店铺设计/房子里外设计/城外/给Codex/大房子.json'))}
H=np.asarray(Image.open('/tmp/h/gamedata/高度图_16位.png')).astype(float)/50-200
N={1931:90,1933:58.5,1935:98,1937:94.4,1939:102.5,1941:104.8,1943:95,1951:64.6,1961:47.7,1962:47.7,1965:87.5,36:16.2,16630:90,16633:56.3,16636:98,16639:94.4,16642:102.5,16648:97.5,16658:62.7,16673:47.7,16600:16.2}
L=[]
for i,z in N.items():
    if abs(F[i][1]-z)>.04: L.append([i,F[i][1],z]);F[i][1]=z;F[i][5]=round(z+F[i][4],1)
json.dump(L,open('/tmp/h/lift372.json','w'));json.dump(O,open(G,'w'),ensure_ascii=False,separators=(',',':'))
R=[]
for s,e,n in((1930,16630,'半山驿站'),(1932,16633,'落羽站'),(1934,16636,'东岔口站'),(1936,16639,'风沙站'),(1938,16642,'西湾站'),(1942,16648,'渡口站'),(1950,16658,'桥头站'),(1960,16673,'南灯站'),(35,16600,'茶山站')):
    q=D[e]['位置'];x,y=q['门面正中'];o=[-v for v in q['往屋里']];f=N[e]
    z=[H[int((y+o[1]*k)//6),int((x+o[0]*k)//6)] for k in(6,8,10)];z=round(float(np.median(z)),2);d=round(z-f,2);k=max(1,round(abs(d)/.165))
    if abs(d)<.12: continue
    l=k*.3+(1.5 if k>12 else 0)
    R.append(dict(站=n,进站口=e,进站口地面=f,站前广场=z,从进站口出去='下' if d<0 else '上',几级=k,级高=round(abs(d)/k,3),级深=.3,中间平台=1.5 if k>12 else 0,宽=3.0,起=[round(x,2),round(y,2)],到=[round(x+o[0]*l,2),round(y+o[1]*l,2)],旁边='一部小升降台，1.2 × 1.5 米，给轮椅和行李' if abs(d)>.7 else '一条缓坡，不超过 1:12'))
json.dump({'说明':'进站口跟车站一楼一样高，站前广场比它高或矮的地方做石台阶，两边有扶手，黄色盲道接到台阶上下两头。广场的高度照高度图，差几厘米照实地改级高','站':R},open('/tmp/cw/站前台阶.json','w'),ensure_ascii=False,indent=1)
print(L);[print(list(r.values())[:10]) for r in R]
