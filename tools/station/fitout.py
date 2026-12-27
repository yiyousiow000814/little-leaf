# Called in plan() for each floor. Keep two through-aisles to the stairs.
def dress(p,num,i,k,w,d,sx,z,tint,solid,put):
 f=d*.5
 if i==419:return
 def post(x,y):
  solid(x,y,z,.268,.285,2.817,'754125')
  for h,r,sz,c in [(.15,.38,.29,wood),(.32,.39,.064,'f0b86b'),(.43,.299,.138,'be7a44'),(2.29,.311,.095,'cb884d'),(2.414,.36,.074,gold),(2.68,.416,.399,wood)]:
   block(x,y,z+h,r,r,sz,c)
 def colonnade(a,b,y):
  for x in [a,b]:post(x,y)
  block((a+b)/2,y,z+2.718,b-a,.308,.344,'834927')
  block((a+b)/2,y,z+2.546,b-a,.314,.056,'d49a59')
  for x,s in [(a,1),(b,-1)]:
   for j in range(8):
    u=.137+.127*j
    drop=.605*(1.-j/8)**2.41
    block(x+u*s,y,z+2.554-drop/2,.137,.222,drop+.056,'965231')
    beam((x+(u-.067)*s,y,z+2.523-drop),(x+(u+.062)*s,y,z+2.523-.605*(1.-(j+1)/8)**2.41),.04,'e6b168')
 def panel(x,y,sz):
  block(x,y,z+1.462,sz,.113,1.71,'70442a')
  block(x,y+.062,z+1.462,sz-.14,.038,1.583,'ffcc87')
  block(x,y+.086,z+1.462,sz-.204,.043,1.489,'436858')
  leaf(x,y+.124,z+1.461,.436)
  for a in [-1,1]:
   for j in range(3):disc(x+a*(.607+.139*j),y+.139,z+1.462,.033,'eac586',7)
 def display(x,y):
  solid(x,y,z,1.46,.627,.76,'8b5431')
  for a in [-1,1]:
   block(x+a*.342,y+.321,z+.429,.604,.082,.493,'bc743f')
   disc(x+a*.268,y+.392,z+.43,.039,gold,8)
  block(x,y,z+.786,1.521,.74,.128,'dda05a')
  put('flowerpot',x-.341,y,z+.85,0,.595)
  for j in range(4):block(x+.356,y,z+.889+j*.082,.45,.32,.075,['bd5351','845331','789873','e1a754'][j],0,j*.093)
 if i==462:
  for s in [-1,1]:
   colonnade(4*s-3,4*s+3,6)
   for j in range(4):put('oak_plant',s*(1.8+j*5.34),-2.112,z,0,1.49,[.97,.97,1.73])
  return
 if i==2082:
  for s in [-1,1]:
   for j in [2,3,4,5]:
    u=s*(2.4+j*5.33)
    colonnade(u-2.39,u+2.39,2.822)
    put('oak_plant',u,3.66,z,0,1.35,[.84,.86,1.78])
   for j in range(4):
    u=s*(j+1)*3
    block(u,-f+1.94,z+2.087,2.17,.193,.562,'375659')
    label(u,-f+2.077,z+2.071,'0'+str(4-j if s<0 else j+5),.369,'fff2c3')
    for t in [-1,1]:pole(u+t*1.066,-f+1.94,z+1.002,.035,1.755,gold)
  clock(0,-f+.663,z+1.758,.713)
  return
 furnish(p,num,k,z,put,solid,post,colonnade,panel,display)
