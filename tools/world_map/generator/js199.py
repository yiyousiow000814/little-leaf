# js199: stone stairs in four flights (雾泉分校), five cloths over the cars of 沙舟车坊; safe to run again
import sys
f=sys.argv[1]+'/sprites.js';s=open(f,encoding='utf8').read();a='    fbstair: ['
b="""    zstair: [1, g => { box(g, .5, .7, 8, 3, sh); box(g, 0, 0, 8, 3, '#b9b2a4'); g.fillStyle = 'rgba(84,78,68,.45)'; for (const y of [-1.4, .1]) for (let i = 0; i < 18; i++) g.fillRect(-2.7 + i * .3, y, .05, 1.3); g.fillStyle = '#8d8678'; g.fillRect(-2.8, -.07, 5.6, .14); g.fillStyle = '#6e7d58'; g.fillRect(-4, -1.55, 8, .1); g.fillRect(-4, 1.45, 8, .1); g.fillStyle = '#c9c3b6'; box(g, -3.4, 0, 1.1, 2.7, '#c9c3b6'); box(g, 3.4, 0, 1.1, 2.7, '#c9c3b6'); }],
    sandawn: [1, g => { box(g, .5, .8, 18.8, 7.2, sh); const q = [[-9.4, 4.4, '#d9b98a'], [-5, 3.45, '#cfa06a'], [-1.55, 3.1, '#e0c79a'], [1.55, 3.45, '#c98f6a'], [5, 4.4, '#d3ab78']]; q.forEach(([x, w, c], i) => { box(g, x + w / 2, (i % 2) * .2 - .1, w - .06, 7.2, c); g.fillStyle = 'rgba(255,250,235,.22)'; g.fillRect(x + w * .2, -3.5, .5, 7); g.fillStyle = 'rgba(80,56,36,.14)'; g.fillRect(x + w * .68, -3.5, .45, 7); }); g.fillStyle = '#7a5a40'; for (let i = 0; i < 6; i++) { g.beginPath(); g.arc(-9.3 + i * 3.72, 3.5, .1, 0, 7); g.fill(); } }],
"""
if 'zstair:' not in s: assert s.count(a)==1;open(f,'w',encoding='utf8').write(s.replace(a,b+a))
