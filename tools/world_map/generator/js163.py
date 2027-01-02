# js163: the dome kiln of 红岩村 gets a picture
import sys
p=sys.argv[1]+'/sprites.js';s=open(p,encoding='utf8').read()
if 'kilnd:' not in s:
    a="tactile: [2.4,";assert s.count(a)==1
    s=s.replace(a,"""kilnd: [4, g => { const c = (x, y, r, f) => { g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = f; g.fill(); };
      c(.45, .55, 2.5, 'rgba(30,22,24,.28)'); box(g, 2.7, 0, 1.7, 1.5, '#8f4f38'); box(g, 2.8, 0, 1.5, .8, '#3a2622'); c(0, 0, 2.45, '#8a4a35'); c(0, 0, 2.25, '#b8694a'); c(-.35, -.4, 1.75, '#c67a58'); c(-.6, -.7, 1, '#d58d69');
      g.strokeStyle = 'rgba(95,45,32,.45)'; g.lineWidth = .06; for (const r of [.8, 1.2, 1.6, 2]) { g.beginPath(); g.arc(0, 0, r, 0, 7); g.stroke(); } for (let i = 0; i < 22; i++) { const w = i * .2856, r = i % 2 ? 1.2 : .8; g.beginPath(); g.moveTo(Math.cos(w) * r, Math.sin(w) * r); g.lineTo(Math.cos(w) * (r + .4), Math.sin(w) * (r + .4)); g.moveTo(Math.cos(w + .14) * (r + .8), Math.sin(w + .14) * (r + .8)); g.lineTo(Math.cos(w + .14) * (r + 1.1), Math.sin(w + .14) * (r + 1.1)); g.stroke(); }
      c(0, 0, .55, '#7a3f2e'); c(0, 0, .36, '#241817'); }],
    """+a);open(p,'w',encoding='utf8').write(s);print('js163 ok')
