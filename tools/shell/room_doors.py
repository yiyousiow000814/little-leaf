"""Internal door frames and movable joinery. Coordinates are local to each home."""
from craft import *
from joinery import sliding, inset_hinges, bronze, gold, GAP, PANEL

def install(g,house,wall_color,panels=None):
 # hinge side, centre of the measured opening, panel, bathroom
 layout={
  12102:[(1,1.70,5.67,teal,True)],
  12157:[(-1,-2.20,6.35,'966048',False),(1,-.40,6.35,'438385',True),(1,1.35,6.35,'577c91',False)],
  12109:[(-1,-3.,5.75,'709256',True),(0,1.55,4.65,'849560',False)]}
 for i,(sign,x,v,color,privacy) in enumerate(panels if panels is not None else layout[house]):
  f=g.sub(x,-v,0,0 if sign else -pi/2)
  lintel=layer(f,'rafters')
  lintel.b(0,0,2.328,1.10,.10,.344,wall_color,True)
  reveal=.5485 if sign else .532
  for side in (-1,1):
   f.b(side*(reveal+.009),-.01 if sign else 0,1.078,.018,.159 if sign else .139,2.156,wood,True)
   for t in (-1,1):
    f.b(side*(reveal+.036),t*.066,1.095,.071,.034,2.186,oak)
    f.b(side*(reveal+.009),t*.084,1.083,.013,.012,2.166,wood)
   lintel.b(0,side*.065,2.172,1.227,.041,.087,wood)
   lintel.b(0,side*.074,2.218,1.274,.066,.023,oak)
  lintel.b(0,0,2.14,1.108,.125,.035,oak)
  if sign:
   # Rebated stops hide light around the closed leaf.
   for side in (-1,1):f.b(side*.544,-.038,1.066,.028,.03,2.115,wood)
   lintel.b(0,-.038,2.101,1.077,.03,.052,wood)
  width=2*(reveal-GAP) if sign else 1.123
  z=-.073 if sign else .162
  if not sign:
   # Overlap the top and sides, leaving a running gap behind the slider.
   lintel.b(0,.067,2.103,1.076,.106,.094,wood)
   for side in (-1,1):f.b(side*.55,.092,1.05,.035,.036,2.10,wood)
  leaf=layer(f.sub(0,z),'door'+str(i))
  # Bedroom leaves stop against the return walls at a right angle.
  angle=90 if house==12157 and not privacy else 96
  meta.setdefault('doors',{})[leaf.key]=dict(center=f.at(0,z,1.062),
   yaw=f.a,depth=PANEL if sign else .064,turn=sign*radians(angle),travel=0 if sign else 1.12,width=width,height=2.059)
  leaf.b(0,0,1.062,width,.028 if sign else .039,2.059,color)
  for t in (-1,1):
   for sx in (-1,1):
    leaf.b(sx*(width/2-.049),t*(.015 if sign else .021),1.062,.095,.006 if sign else .015,2.056,shade(color,.91))
   for h in [.114,.846,2.023]:
    leaf.b(0,t*(.015 if sign else .022),h,width-.156,.006 if sign else .014,.137,shade(color,.94))
   for h,hh in [(.48,.56),(1.432,1.011)]:
    leaf.b(0,t*(.013 if sign else .021),h,width-.205,.004 if sign else .011,hh,shade(color,.73))
    for j in range(5):
     w=(width-.234)/5
     leaf.b((j-2)*w,t*(.016 if sign else .028),h,w-.004,.004 if sign else .01,hh-.029,shade(color,1.05+.023*sin(j+house)))
   if privacy:
    for k in (-1,1):leaf.b(k*(width-.35)/2,t*.031,.438,.019,.032,.314,shade(color,.88))
    for j in range(5):
     leaf.b(0,t*.029,.322+.058*j,width-.347,.023,.051,shade(color,.82))
     leaf.b(0,t*.042,.344+.058*j,width-.353,.008,.009,shade(color,1.21))
   a=(sign or -1)*(width/2-.107)
   if sign:
    # Turned knob, spindle and two small slotted fasteners on each face.
    for depth,length,r,c in [(.017,.008,.047,bronze),(.024,.004,.042,gold),(.027,.009,.021,brass),(.035,.016,.014,bronze)]:
     leaf.rod((a,t*depth,1.027),(a,t*(depth+length),1.027),r,c,n=24)
    for k in [-1,1]:
     leaf.rod((a,t*.027,1.027+k*.031),(a,t*.030,1.027+k*.031),.0045,brass,n=10)
     leaf.b(a,t*.030,1.027+k*.031,.005,.001,.001,tar)
    globe(leaf,a,t*.056,1.027,.029,brass,sy=.62,n=20)
   else:
    # Low-profile pull clears both sides of the casing.
    a=-width/2+.052
    leaf.b(a,t*.031,1.016,.065,.009,.164,bronze)
    leaf.b(a,t*.036,1.016,.045,.004,.147,tar)
    for k in (-1,1):
     leaf.b(a+k*.025,t*.039,1.016,.009,.009,.162,gold)
     leaf.b(a,t*.039,1.016+.077*k,.048,.009,.009,gold)
  spec=meta['doors'][leaf.key]
  if sign:
   spec['hinge']=inset_hinges(f,leaf,sign,reveal,z)
   catch=sign*width/2
   leaf.b(catch,0,1.027,.002,.025,.117,bronze)
   leaf.b(catch+sign*.001,0,1.027,.001,.014,.026,gold)
   f.b(sign*reveal,z,1.027,.002,.033,.126,bronze)
   f.b(sign*(reveal-.001),z,1.027,.001,.023,.039,tar)
  else:
   spec['hinge']=f.at(0,z)
   sliding(f,leaf,z)

def entrance(frame,opening,height,color,yard,angle=None):
 # Street doors open inside, clear of the steps. The yard has a partition
 # directly behind its right jamb, so that pair opens into the sheltered court.
 f=frame.sub(0,.062,0,pi) if yard else frame.sub(0,-.062)
 if angle is None:angle=96 if opening<1.2 else 108
 name='doorYard' if yard else 'doorFront'
 half=opening/2
 plane=-.073
 meeting=.003
 width=half-GAP-meeting
 bottom=.024
 h=height-bottom-.012
 center=bottom+h*.5
 f.b(0,-.012,height-.009,opening,.082,.044,wood)
 for side in [-1,1]:
  f.b(-side*(half-.014),-.037,center,.028,.032,h,wood)
  leaf=layer(f.sub(0,plane),name+('L' if (side<0)==yard else 'R'))
  x=-side*(width/2+meeting)
  pin=inset_hinges(f,leaf,side,half,plane)
  meta.setdefault('doors',{})[leaf.key]=dict(center=leaf.at(x,0,center),yaw=f.a,
    hinge=pin,turn=side*radians(angle),inward=not yard,travel=0,
    width=width,depth=PANEL,height=h,pair=leaf.key[:-1],focus=leaf.at(0,0,1.06))
  leaf.b(x,0,center,width,.028,h,shade(color,.78))
  if side<0:
   # Astragal laps the meeting edge on the swing side.
   leaf.b(.021,-.023,center,.025,.013,h-.002,shade(color,.83))
   leaf.b(.004,-.033,center,.052,.011,h-.004,shade(color,1.07))
  planks=[shade(color,U(.91,1.08)) for _ in range(5)]
  for face in [-1,1]:
   for k in [-1,1]:
    leaf.b(x+k*(width/2-.034),face*.015,center,.067,.006,h,color)
   for z,depth in [(.099,.146),(1.064,.145),(height-.083,.134)]:
    leaf.b(x,face*.015,z,width-.134,.006,depth,shade(color,.95))
   for a,b in [(.172,.992),(1.136,height-.15)]:
    pitch=(width-.15)/5
    for j,tint in enumerate(planks):
     leaf.b(x+(j-2)*pitch,face*.015,(a+b)/2,pitch-.003,.004,b-a-.012,tint)
    for z in (a+.005,b-.005):
     leaf.b(x,face*.017,z,width-.133,.002,.012,shade(color,1.14))
   # Escutcheon, through spindle, knob and keyhole.
   lock=-side*.073
   leaf.b(lock,face*.022,1.035,.068,.011,.17,'754424')
   leaf.b(lock,face*.029,1.035,.056,.005,.159,brass)
   leaf.rod((lock,face*.03,1.063),(lock,face*.073,1.063),.016,brass,n=16)
   globe(leaf,lock,face*.077,1.063,.035,'e1ad58',sy=.63,n=18)
   globe(leaf,lock,face*.032,.992,.007,tar,sy=.47,sz=1.52,n=10)
