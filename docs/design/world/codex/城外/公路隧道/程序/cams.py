from lay import *
def P(s,x,h):c,n,_=at(float(s));q=c[:2]+n*x;return [float(q[0]-OX),float(c[2]+h),float(q[1]-OZ)]
def yaw(s0,x0,s1,x1):a,b=P(s0,x0,0),P(s1,x1,0);return math.atan2(b[0]-a[0],b[2]-a[2])
_az=lambda p:(math.degrees(math.atan2(p.o[0],-p.o[1]))+(36 if p.sg>0 else -24))%360          # 太阳在洞口斜前方，只为拍照
az0,az1=(212,318) if KEY.startswith('环林') else (_az(PO[0]),_az(PO[1]))
mid=104 if KEY.startswith('环林公路_2739') else LEN*.42
C={
'洞口':dict(a=P(-21,-3.2*RH/6,1.9),b=P(0,.6,3.4),fov=58,az=az0,h=44,man=P(-5.5,-RH-.9,-.1)+[yaw(-5.5,-RH-.9,-21,-3)]),
'洞口_进去一点':dict(a=P(1.5,-1.5,1.7),b=P(20,-2.5,2.1),fov=68,az=az0,h=44),
'洞中间':dict(a=P(mid,-1.8*RH/6,1.65),b=P(mid+20,-.5,2.2),fov=66,man=P(mid+8,W-.55,HK)+[yaw(mid+8,W-.6,mid,0)],**{'in':True}),
'弯道':dict(a=P(20,2.2,1.65),b=P(38,-1.2,2.1),fov=68),
'往外看':dict(a=P(184,-1.8,1.65),b=P(206,0,2.3),fov=62),
'凹洞':dict(a=P(150.6,1.2,1.7),b=P(155.3,7.9,1.5),fov=58,man=P(157.2,6.8,HK)+[yaw(157.2,6.8,151,1)],**{'in':True}),
'灯近看':dict(a=P(97,3.,2.2),b=P(100.3,6.9,4.5),fov=50),
'路边近看':dict(a=P(64,2.9,1.5),b=P(66.5,6.6,.3),fov=55),
'口子脚':dict(a=P(-5,-3.5,1.6),b=P(.5,-7.6,.6),fov=58,az=az0,h=44),
'东口上方':dict(a=P(-32,-16,17),b=P(3,0,4),fov=55,az=az0,h=44),
'西口':dict(a=P(LEN+19,2.,1.9),b=P(LEN,0,3.4),fov=60,az=az1,h=42),
'西口上方':dict(a=P(LEN+30,14,17),b=P(LEN-3,0,4),fov=55,az=az1,h=42),
'石头接墙板':dict(a=P(11,1,1.7),b=P(6,-7.5,2.4),fov=62),
'顶上':dict(a=P(70,0,1.6),b=P(76,.5,6.6),fov=75),
'走道':dict(a=P(118,6.95,1.7),b=P(135,6.6,1.5),fov=62),
'凹洞石圈':dict(a=P(97,1,1.6),b=P(100,-7.5,1.3),fov=58),
}
for k in('弯道','灯近看','路边近看','石头接墙板','顶上','走道','凹洞石圈'):C[k]['in']=True
C.update({
'凹洞正面':dict(a=P(155,4.2,1.5),b=P(155,8,1.35),fov=52,**{'in':True}),
'牌子近看':dict(a=P(74,-3.6,1.7),b=P(75.5,-7.5,1.65),fov=45,**{'in':True}),
'灯很近':dict(a=P(98.6,4.6,3.6),b=P(100,6.8,4.75),fov=45,**{'in':True}),
'走道头':dict(a=P(LEN+4.5,3.6,1.5),b=P(LEN+.6,7.2,.3),fov=58,az=az1,h=42),
'压顶近看':dict(a=P(-7,5,8),b=P(0,9.8,8),fov=50,az=az0,h=44),
'翼墙头':dict(a=P(-13,8,1.7),b=P(-8.5,16,1),fov=58,az=az0,h=44),
'路口地':dict(a=P(LEN+16,0,3),b=P(LEN+24,2,0),fov=65,az=az1,h=42),
'盖土_左边':dict(a=P(88,-45,20),b=P(90,0,5),fov=62,az=az0,h=44),
})
for i,p in enumerate(PO):
    for e,nm in((-1,'左'),(1,'右')):
        a=p.xy(e*1.,26.);b=p.xy(e*(PW+2.5),3.);C[f'翼墙高看_{i}{nm}']=dict(a=[float(a[0]-OX),p.z+4.9,float(a[1]-OZ)],b=[float(b[0]-OX),p.z+3.,float(b[1]-OZ)],fov=40,az=az0 if i==0 else az1,h=44)
        a=p.xy(e*(PW+10),9.);b=p.xy(e*(PW+2.5),3.);C[f'翼墙背后_{i}{nm}']=dict(a=[float(a[0]-OX),p.z+9.,float(a[1]-OZ)],b=[float(b[0]-OX),p.z+3.,float(b[1]-OZ)],fov=50,az=az0 if i==0 else az1,h=44)
C['洞口_晚上']=dict(C['洞口'],night=True);C['洞口_晚上'].pop('man');C['往外看_晚上']=dict(C['往外看'],night=True)
for p in PO:
    a=p.c+p.o*13;C['正_'+p.nm]=dict(a=[float(a[0]-OX),p.z+4.6,float(a[1]-OZ)],b=[float(p.c[0]-OX),p.z+4.6,float(p.c[1]-OZ)],fov=50,ortho=19.125,az=az0 if p.sg>0 else 318,h=44)
C['正_凹洞']=dict(a=P(156.,3.,1.44),b=P(156.,8,1.44),fov=50,ortho=3.9,**{'in':True})
C['正_断面']=dict(a=P(97.,0,3.3),b=P(100.,0,3.3),fov=50,ortho=9.,**{'in':True});t_=at(97.)[2];C['正_断面']['b']=[C['正_断面']['a'][0]+float(t_[0])*5,C['正_断面']['a'][1],C['正_断面']['a'][2]+float(t_[1])*5]
if LEN>300:
    F=json.load(open(OUT+'灯.json'))['风机'];f=F[2]['离东口'];C['风机']=dict(a=P(f-13,-1.8,1.65),b=P(f,.2,4.6),fov=62,**{'in':True});C['风机近看']=dict(a=P(f-5.5,-.2,3.6),b=P(f,1.0,5.8),fov=52,**{'in':True});C['长洞']=dict(a=P(f-34,-1.8,1.65),b=P(f-10,-.6,2.6),fov=64,man=P(f-27,6.95,HK)+[yaw(f-27,6.9,f-34,0)],**{'in':True})
    s=json.load(open(OUT+'灯.json'))['设备']['车道灯'][1];C['车道灯']=dict(a=P(s-16,-1.8,1.7),b=P(s,0,4.3),fov=55,**{'in':True})
D_=json.load(open(OUT+'灯.json'))['设备']
for k,h in(('检修门',1.2),('喇叭',3.6),('摄像头',3.7)):
    if D_[k]:q=D_[k][0];e=1 if q['哪边']=='右' else -1;C[k]=dict(a=P(q['离东口']-3.2,e*2.6,1.8),b=P(q['离东口'],e*7.2,h),fov=55,**{'in':True})
q=D_['检查井'][0];C['井盖']=dict(a=P(q['离东口']-3,(1 if q['哪边']=='右' else -1)*2.5,1.6),b=P(q['离东口'],(1 if q['哪边']=='右' else -1)*4.75,0),fov=45,**{'in':True});C['名牌']=dict(a=P(-9,-1,2),b=P(0,0,7.9),fov=30,az=az0,h=44);C['翼墙右_西']=dict(a=P(LEN+10,1,3),b=P(LEN+4,-13,4),fov=55,az=az1,h=42)
R_=[r for r in json.load(open(OUT+'灯.json')).get('路面',{}).get('箭头',[]) if r['朝']=='大'];q=R_[len(R_)//3]['离东口'] if R_ else 20;n_=json.load(open(OUT+'尺寸和位置.json'))['凹洞'][0];e=1 if n_['哪边']=='右' else -1;C['电话牌']=dict(a=P(n_['离东口']-7,e*(W-.75),1.68),b=P(n_['离东口'],e*(W-.6),2.1),fov=52,**{'in':True});C['电话牌_抬头']=dict(a=P(n_['离东口']-1.2,e*(W-2.2),1.68),b=P(n_['离东口']+.9,e*(W-.45),2.4),fov=50,**{'in':True});C['电话牌_抬头2']=dict(a=P(n_['离东口']+3.8,e*(W-2.2),1.68),b=P(n_['离东口']+1.3,e*(W-.45),2.4),fov=50,**{'in':True});C['远看']=dict(a=[float(v) for v in (lambda a:(a[0]-OX,PO[0].z+14.,a[1]-OZ))(PO[0].xy(6,70.))],b=P(0,0,4),fov=24,az=az0,h=44);C['远看_简单']=dict(C['远看'],simple=True);C['洞里_简单']=dict(C['洞中间'],simple=True);C['电话牌_远']=dict(a=P(n_['离东口']-13,-1.9 if e<0 else 1.9,1.5),b=P(n_['离东口']+2,e*(W-1),2.4),fov=40,**{'in':True});C['电话牌_旧角度']=dict(a=P(50-4.6,-(W-4.6) if e<0 else W-4.6,1.75),b=P(50,e*W,2.35),fov=52,**{'in':True});C['开车看']=dict(a=P(q-11,-1.9,1.5),b=P(q+18,-1.1,1.0),fov=66,**{'in':True});C['走道上看']=dict(a=P(60,(RH+W)/2+.1,1.68),b=P(78,-.5,.6),fov=64,**{'in':True})
if __name__!="__main__":sys.argv=["",]
n=sys.argv[1:] or list(C);open(ROOT+f'gd/公路隧道/{KEY}/隧道.tscn','w').write(f'[gd_scene load_steps=2 format=3]\n[ext_resource type="Script" path="res://公路隧道/共用/公路隧道.gd" id="1"]\n[node name="{KEY}" type="Node3D"]\ntransform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, {OX:g}, 0, {OZ:g})\nscript = ExtResource("1")\n')
json.dump(dict(scene=f'res://公路隧道/{KEY}/隧道.tscn',cams=[dict(C[k],n=k) for k in n]),open(ROOT+'gd/cam.json','w'),ensure_ascii=False)
