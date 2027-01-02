# js193: a car tower that was made higher casts the longer shadow
import sys
p=sys.argv[1]
def ed(f,L):
    s=open(p+'/'+f,encoding='utf8').read()
    for a,b in L: assert s.count(a)==1,(f,a[:60],s.count(a));s=s.replace(a,b)
    open(p+'/'+f,'w',encoding='utf8').write(s)
ed('marks.js',[("R = i => H(i, m.sd + 950), v = shade(m, 24); box(0, 0, w, d, '#c9ccca');","R = i => H(i, m.sd + 950), v = shade(m, m.hh || 24); box(0, 0, w, d, '#c9ccca');")])
