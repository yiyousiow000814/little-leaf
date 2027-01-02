# js195: wooden stairs in flights that turn back (雪山村庄, 缆车坡); safe to run again
import sys
f=sys.argv[1]+'/sprites.js';s=open(f,encoding='utf8').read();a='    fbstair: ['
b="""    wstair: [.7, g => { box(g, .35, .45, 6, 2.6, sh); box(g, 0, 0, 6, 2.6, '#a87449'); box(g, -2.4, 0, 1.2, 2.6, '#bd8a5b'); box(g, 2.4, 0, 1.2, 2.6, '#bd8a5b'); g.fillStyle = '#7d5232'; for (let i = 0; i < 12; i++) { g.fillRect(-1.8 + i * .3, -1.2, .06, 1.12); g.fillRect(-1.8 + i * .3, .1, .06, 1.12); } g.fillStyle = '#6a4329'; g.fillRect(-3, -1.3, 6, .12); g.fillRect(-3, 1.18, 4.8, .12); g.fillRect(-1.8, -.06, 3.6, .12); g.fillRect(-3, -1.3, .12, 2.6); g.fillRect(2.88, -1.3, .12, 2.6); }],
"""
if 'wstair:' not in s: assert s.count(a)==1;open(f,'w',encoding='utf8').write(s.replace(a,b+a))
