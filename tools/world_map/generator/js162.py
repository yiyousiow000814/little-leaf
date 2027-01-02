# js162: bean fields get their rows
import sys,re
p=sys.argv[1]+'/paint.js';s=open(p,encoding='utf8').read()
if 'bean:' not in s:
    s=s.replace("vegbed: '#7a5a3f',","vegbed: '#7a5a3f', bean: '#bcae80',",1).replace("vegbed: ['#7fa045', 1.5, .8],","vegbed: ['#7fa045', 1.5, .8], bean: ['#7d9f55', 2.4, 1.25],",1);assert s.count('bean:')==2
    open(p,'w',encoding='utf8').write(s);print('js162 ok')
