# js181: the blue car (car_b) had no drawing, 299 parked cars were invisible
import sys
p=sys.argv[1]+'/sprites.js';s=open(p,encoding='utf8').read()
for a,b in(("car_y: ['#d9b04a', '#d9a645'],"," car_b: ['#5f93ab', '#6b8fb0', '#4f7f96'],"),("car_y: [4, 2.12],"," car_b: [4.4, 1.9],"),("CARL = { car: [4.4","") ):
    assert s.count(a)==1,a;s=s.replace(a,a+b)
a="  const CARC = {";assert s.count(a)==1;s=s.replace(a,"  if (!OBJ.car_b) OBJ.car_b = OBJ.car;\n"+a)
open(p,'w',encoding='utf8').write(s)
