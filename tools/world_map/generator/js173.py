# js173: wood stacks under snow
import sys
p=sys.argv[1]+'/sprites.js';s=open(p,encoding='utf8').read();a="    logs: [.8, g =>";assert s.count(a)==1
s=s.replace(a,"""    logs_s: [.8, g => { for (let i = 0; i < 5; i++) { box(g, .3, -2.4 + i * 1.2 + .3, 8, 1.1, sh); box(g, 0, -2.4 + i * 1.2, 8, 1.1, i % 2 ? '#a57c55' : '#93694a'); circ(g, 4, -2.4 + i * 1.2, .5, '#dcbd8f'); } for (let i = 0; i < 5; i++) { const y = -2.4 + i * 1.2; g.fillStyle = '#f7fafc'; g.beginPath(); g.roundRect(-3.9 + .5 * Ground.hash(i, 2, 7), y - .5, 7.2 - 1.1 * Ground.hash(i, 3, 7), .8, .35); g.fill(); g.fillStyle = 'rgba(140,166,190,.35)'; g.fillRect(-3.4, y + .22, 6, .08); } }],
"""+a);open(p,'w',encoding='utf8').write(s);print('js173 ok')
