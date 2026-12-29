"""Stone-base white windmill and a single rotating sail assembly."""
from math import sin,cos,pi,tau,atan2
from mesh import Frame,shade

def mill(part,level,meta):
 x,y=part['x'],part['y']
 h,_,wall,total,_=level
 a=part['angle']+pi
 f=Frame(x,y,h,a,'Walls')
 def course(k,z1,z2,r,r2,c):
  f.sub(0,0,key=k).rod((0,0,z1),(0,0,z2),r,c,r2,48,k=='Walls')
 # The new four-storey survey already includes the upper gallery.
 updated=total<18
 eaves=wall if updated else wall+3.6
 top=4.15 if updated else 3.44
 def radius(z):return 5.55-(z+1.6)*(5.55-top)/(eaves+1.6)
 course('Walls',-1.6,eaves,5.55,top,'f4ecd7')
 course('Stone',-2.,1.22,5.62,5.25,'b7a98a')
 course('Stone',1.21,1.4,5.36,5.34,'ead8b7')
 for z in [4.95,10.35,15.42]:
  z*=eaves/15.8
  r=radius(z)
  course('Walls',z,z+.17,r+.103,r+.101,'e4d6b9')
 for i in range(16):
  dz=(total-.2-eaves)/16
  z=eaves+i*dz
  r=4.17-i*.25
  course('Roofs',z,z+dz+.025,r,r-.35,shade('7a4a32' if updated else 'a2442f',1.+.045*cos(2.3*i)))
 course('Timber',eaves-.28,eaves+.06,top+.04,4.24,'6b432c')
 course('Iron',total-.24,total,.32,.07,'594438')
 for idx in range(6):
  t=tau*idx/6
  q=f.sub(0,0,0,t,'Timber')
  for elev in (3.42,8.11,13.38):
   if idx in (0,1) and elev<5:continue
   elev*=eaves/15.8
   r=radius(elev)
   q.b(0,r,elev,1.18,.34,1.78,'68432c')
   q.sub(0,0,key='Windows').b(0,r+.18,elev,.91,.02,1.48,'536566')
   q.b(0,r+.2,elev,.055,.08,1.55,'ecdcb1')
   q.b(0,r+.2,elev,.95,.07,.066,'ecdcb1')
   q.b(0,r+.14,elev-.86,1.44,.51,.135,'a77149')
 door=atan2(.7,5.1)-a
 q=f.sub(0,0,0,door,'Timber')
 q.b(0,5.3,1.58,2.35,.4,3.24,'715138')
 for j in range(10):q.b((j-4.5)*.2,5.53,1.45,.193,.125,2.9,shade('4f8368',1.+.052*cos(j*4)))
 for i in [-1,1]:
  q.ball(.2*i,5.68,1.28,.075,'cc9445')
  for top in (.45,2.42):q.b(.72*i,5.616,top,.72,.06,.085,'473931')
 q.b(0,5.7,.044,2.81,1.07,.21,'cdbda1',True)
 sails(f,meta,updated)

def sails(f,meta,updated=True):
 # Raised axle keeps the tips clear of the walkway, even at full extension.
 a=f.a
 height=13. if updated else 13.84
 span=9.2/10.86 if updated else 1.
 tilt=pi/36 if updated else 0.
 def axis_point(y,z=0.):return y*cos(tilt)-z*sin(tilt),z*cos(tilt)+y*sin(tilt)
 f.rod((0,2.8,height-4.02*sin(tilt)),(0,6.82,height),.43,'623c26',.27,16)
 rotor=f.sub(0,6.83,height,key='Rotor')
 meta['axle']=list(rotor.at(0,0,0))
 meta['axis']=[-sin(a)*cos(tilt),sin(tilt),cos(a)*cos(tilt)]
 rotor.rod((0,*axis_point(-.4)),(0,*axis_point(.53)),.67,'85522b',.51,12)
 rotor.rod((0,*axis_point(.54)),(0,*axis_point(.79)),.23,'4e4433',.21,14)
 for i in range(4):
  t=i*pi*.5+.18
  def pt(u,v,d=0):return (span*(u*cos(t)-v*sin(t)),*axis_point(d,span*(v*cos(t)+u*sin(t))))
  def beam(u,v,b,c,r):rotor.rod(pt(u,v),pt(b,c),r,'684022',n=8)
  beam(0,0,0,10.86,.132)
  beam(1.22,2.38,2.05,10.35,.077)
  for j in range(12):
   v=2.44+j*.71
   w=1.22+.075*j
   beam(-.22,v,w+.13,v,.057)
   if j==11:continue
   for k in range(3):
    u=.08+(w-.095)*k/3
    b=.08+(w-.095)*(k+1)/3
    def cloth(m,r):return pt(m,v+r,.065*sin(m*2.4)-.17-m*.08)
    rotor.q(cloth(u,.035),cloth(b,.035),cloth(b+.025,.671),cloth(u+.025,.671),shade('f7e6bf',1.-.032*(j%3)))
