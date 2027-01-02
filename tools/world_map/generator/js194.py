# js194: wild trees have one more density, the closest (0.85), for woods and the rows at brooks and fields (user 2026-12-28 15:51); safe to run again
import sys
f=sys.argv[1]+'/ground.js';s=open(f,encoding='utf8').read();a='const P = [0, .10, .26, .5]';b='const P = [.85, .10, .26, .5]'
if b not in s: assert s.count(a)==1;open(f,'w',encoding='utf8').write(s.replace(a,b))
