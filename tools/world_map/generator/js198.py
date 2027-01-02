# js198: open timber stairs of the footbridge at 南灯站, high end on the left; safe to run again
import sys
f=sys.argv[1]+'/sprites.js';s=open(f,encoding='utf8').read();a='    fbstair: ['
b="""    twstair: [1, g => { box(g, .4, .6, 8.34, 1.5, sh); box(g, 0, 0, 8.34, 1.5, '#a98a62'); g.fillStyle = 'rgba(82,60,40,.5)'; for (let i = 0; i < 31; i++) if (i < 13 || i > 16) g.fillRect(-4.15 + i * .27, -.75, .05, 1.5); g.fillStyle = '#7a5d42'; g.fillRect(-4.17, -.82, 8.34, .1); g.fillRect(-4.17, .72, 8.34, .1); }],
"""
if 'twstair:' not in s: assert s.count(a)==1;open(f,'w',encoding='utf8').write(s.replace(a,b+a))
