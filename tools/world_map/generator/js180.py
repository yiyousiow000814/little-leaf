# js180: the ground and the things of 风铃广场 on 贝壳岛
import sys
d=sys.argv[1];p=d+'/paint.js';s=open(p,encoding='utf8').read();a="sandp: '#c9bea5',";assert s.count(a)==1
s=s.replace(a,a+" shellway: '#e6d2a6',");a="      if (a.k === 'foam') {";assert s.count(a)==1
s=s.replace(a,"      if (a.k === 'shellway') { g.beginPath(); rings(a.ps, true); g.fillStyle = AREA.shellway; g.fill('evenodd'); if (k > .7) stroke('rgba(150,120,74,.55)', Math.max(.5, k * .16)); if (k > 3) { dots(a, x1, y1, '#fbf3e2', 1.1, .11); dots(a, x1, y1, '#d9a184', 1.7, .1); } continue; }\n"+a);open(p,'w',encoding='utf8').write(s)
p=d+'/sprites.js';s=open(p,encoding='utf8').read();a="    sandpit: [";assert s.count(a)==1
s=s.replace(a,"""    feast5: [1.2, g => { box(g, .9, 1, 8.4, 4.4, sh); box(g, 0, 0, 8.4, 4.4, '#f3ead6'); for (let i = 0; i < 6; i++) box(g, -3.5 + i * 1.4, 0, .7, 4.4, '#e58f6c'); for (const x of [-4.1, 4.1]) for (const y of [-2.1, 2.1]) circ(g, x, y, .14, '#7a4f33'); box(g, -2, 2.75, 3.4, .42, '#9a6f45'); box(g, 2, 2.75, 3.4, .42, '#9a6f45'); }],
    shelltray5: [2, g => { box(g, .2, .25, 2.6, 1.3, sh); box(g, 0, 0, 2.6, 1.3, '#8d5f3d'); box(g, 0, 0, 2.3, 1, '#c98a62'); for (let i = 0; i < 26; i++) circ(g, -1 + (i * .77) % 2, -.38 + (i * .53) % .8, .07, ['#fbf3e2', '#f3c9b4', '#e8dcc4'][i % 3]); }],
"""+a);open(p,'w',encoding='utf8').write(s);print('js180 ok')
