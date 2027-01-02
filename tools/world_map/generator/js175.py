# js175: a row of flat stones where the paving of a lane meets a bigger road
import sys
p=sys.argv[1]+'/world.js';s=open(p,encoding='utf8').read();a="'mo', 'ed', 'pa'])";assert s.count(a)==1
s=s.replace(a,"'mo', 'ed', 'pa', 'fl'])");open(p,'w',encoding='utf8').write(s)
p=sys.argv[1]+'/paint.js';s=open(p,encoding='utf8').read();a="lines('mo', '#a39a86', k * .5);";assert s.count(a)==1
s=s.replace(a,"lines('fl', '#9c9483', k * .5); lines('fl', '#ddd7c8', k * .42, k > 5 ? [k * .95, k * .05] : undefined); "+a)
a="t === 'bo' || t === 'mo' ? 'butt'";assert s.count(a)==1
s=s.replace(a,"t === 'bo' || t === 'mo' || t === 'fl' ? 'butt'");open(p,'w',encoding='utf8').write(s);print('js175 ok')
# the egg pool of 17371 is shallow now: 2.5 x 0.84 m, its outer edge 0.98 m from the front
import re
p=sys.argv[1]+'/sprites.js';s=open(p,encoding='utf8').read();i=s.index('    sr_egg: [');j=s.index('\n',i);s=s[:i]+"""    sr_egg: [.7, g => { box(g, -.4, .64, 2.5, .84, SH); box(g, -.5, .56, 2.5, .84, '#8a867f'); for (let i = 0; i < 7; i++) { box(g, -1.57 + i * .357, .2, .31, .12, i % 2 ? '#a29e96' : '#75716a'); box(g, -1.57 + i * .357, .92, .31, .12, i % 2 ? '#75716a' : '#a29e96'); } box(g, -.5, .56, 2.16, .58, '#6fb3b8'); box(g, -.8, .46, 1.3, .2, 'rgba(226,246,244,.5)'); for (const x of [-1.05, -.05]) { circ(g, x, .57, .24, '#a8864c'); for (const [a, b] of [[-.08, -.05], [.08, 0], [0, .09]]) circ(g, x + a, .57 + b, .075, '#fbf4e4'); } puff(g, -.5, .3, .8); L(g, [[2.95, 0], [2.95, .3], [.8, .3]], '#b8703f', .12); for (let i = 0; i < 4; i++) L(g, [[1.2 + i * .4, .5], [1.45 + i * .4, .62]], 'rgba(90,84,76,.55)', .05); }],"""+s[j:];open(p,'w',encoding='utf8').write(s);print('js175 pool')
