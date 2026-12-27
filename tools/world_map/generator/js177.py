# js177: a row of six give-way teeth, as on 贝壳岛 in the 3D world (tips towards the waiting driver, 2.45 m wide)
import sys
p=sys.argv[1]+'/sprites.js';s=open(p,encoding='utf8').read();a="    giveway: [1.4, g =>";assert s.count(a)==1
s=s.replace(a,"    yteeth: [1, g => { g.fillStyle = '#fffdf4'; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(-1.2 + i * .42, -.17); g.lineTo(-1.05 + i * .42, .18); g.lineTo(-.9 + i * .42, -.17); g.fill(); } }],\n"+a);open(p,'w',encoding='utf8').write(s);print('js177 ok')
