# 色号、机位、每段数目
import json,csv,collections,math,subprocess,re
O='/tmp/x/pk/out/'
NM=dict(road='大街路面',lane='巷子路面（尽头五段渐变）',laneJ='匠人巷砖路',laneL='灯火巷砖路',pave='人行道石板',sq='广场四周石板',plaza='广场石板（钟楼包没放时才用）',kerb='路缘石面',kerbside='路缘石侧面',medkerb='绿带、花池的石边',medside='绿带石边侧面',soil='泥土、草',islpave='等候岛铺面',islkerb='等候岛石边',islside='等候岛侧面',refuge='绿带缺口的铺面',zebra='斑马线',stop='停车线',line='车道线',paint='箭头、让行线、大三角',bus='巴士停位线和图案',tact='盲道',post='挡车柱',postw='挡车柱白圈',pit='树坑石边',bedkerb='花池石边',bedside='花池侧面',edge='砖巷尽头的界石',wcap='矮墙压顶',wcapside='矮墙压顶侧面',wside='矮墙墙面',step='楼梯踏面',riser='楼梯立面',rail='楼梯扶手',rim='广场外圈石边',rimside='广场外圈侧面',grate='排水口',newhedge='重种的树篱底色（外面是游戏的叶子）',sg_post='牌子的杆',sg_back='牌子背面',sg_edge='牌子的边',sg_red='让行牌红边',sg_white='让行牌白底',sg_blue='掉头牌蓝底',sg_u='掉头牌白箭头')
K={0:'平涂',1:'沥青，细颗粒',2:'石板 0.80×0.55，错缝',3:'方石 0.55，错缝',4:'砖 0.42×0.21，错缝',5:'泥土草地，深浅斑',6:'盲道圆点，15 厘米一格',9:'平涂，侧面、杆、牌'}
C=collections.Counter();N=[]
def geo(w):return json.load(open('/tmp/x/pk/geo_b_plaza.json' if w=='b' else f'/tmp/g/v/geo_{w}.json'))
G=[]
for w in 'abcdefghijkz':
  g=geo(w);t=0
  for p in g['parts']:
    n=len(p['v'])//9;t+=n;C[(p['name'],p['c'],p['k'])]+=n
    if p['name'] in('road','pave','lane','laneJ','laneL','sq','islpave'):
      v=p['v'];G+=[v[i:i+9] for i in range(0,len(v),9)]
  N.append([w,t])
with open(O+'图纸/色号.csv','w',encoding='utf-8-sig',newline='') as f:
  c=csv.writer(f);c.writerow(['节点名','是什么','色号（sRGB，材质本色，没有光）','kind','画法','三角形'])
  for (n,h,k),v in sorted(C.items()):c.writerow([n,NM.get(n) or NM[re.sub(r'_[0-9]+$','',n)],h,k,K[k],v])
import numpy as np
G=np.array(G).reshape(-1,3,3)
def y(x,z):
  a,b,c=G[:,0],G[:,1],G[:,2];d=(b[:,2]-c[:,2])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,2]-c[:,2]);d[np.abs(d)<1e-9]=1e-9
  u=((b[:,2]-c[:,2])*(x-c[:,0])+(c[:,0]-b[:,0])*(z-c[:,2]))/d;v=((c[:,2]-a[:,2])*(x-c[:,0])+(a[:,0]-c[:,0])*(z-c[:,2]))/d
  m=(u>=-.001)&(v>=-.001)&(u+v<=1.001);h=(u*a[:,1]+v*b[:,1]+(1-u-v)*c[:,1])[m]
  if len(h):return float(h.max())
  i=np.argmin(np.hypot(G[:,0,0]-x,G[:,0,2]-z));return float(G[i,0,1])
T=dict(AR='第六版_1',Y3='第六版_2',U1='第六版_3',D1='第六版_4、8 右上',D5='第六版_5',I2='第六版_6',A3='第六版_7',T80='第六版_8 左上',T670='第六版_8 左中',T870='第六版_8 右中',T950='第六版_8 左下',T1050='第六版_8 右下')
subprocess.run(['python3','-I','/tmp/x/vw5_pk.py',*T],check=True,cwd='/tmp/x/pk')
with open(O+'数据/机位.csv','w',encoding='utf-8-sig',newline='') as f:
  c=csv.writer(f);c.writerow(['图','眼睛x','眼睛y','眼睛z','看向x','看向y','看向z','垂直视角','几点'])
  for n,a,b,h,fv in json.load(open('/tmp/x/pk/cams.json')):c.writerow([T[n],a[0],round(y(a[0],a[2])+a[1],2),a[2],b[0],round(y(b[0],b[2])+b[1],2),b[2],fv,h])
print(N,sum(n for _,n in N),len(C))
