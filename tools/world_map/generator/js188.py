# js188: 枫林城 (piles of the old bridge, a mended roof) and the broken things: old boats, fallen roofs, grass on them
import sys
p=sys.argv[1]
def ed(f,L):
    s=open(p+'/'+f,encoding='utf8').read()
    for a,b in L: assert s.count(a)==1,(f,a[:60],s.count(a));s=s.replace(a,b)
    open(p+'/'+f,'w',encoding='utf8').write(s)
ed('paint.js',[("/^(过街的石拱|雪檐|两家之间|","/^(塌掉的屋顶|屋顶上的草|堆上来的沙|压着屋顶的|新补的瓦|旧桥桩|过街的石拱|雪檐|两家之间|")])
ed('sprites.js',[("    rowboat: [.7,","""    boat_flip: [.7, g => { ov(g, .25, .35, 2.7, 1.15, 'rgba(48,38,56,.24)'); ov(g, 0, 0, 2.6, 1.02, '#8f7a68'); ov(g, 0, -.3, 2.3, .5, '#a48d78'); g.strokeStyle = '#5f4c42'; g.lineWidth = .12; g.beginPath(); g.moveTo(-2.5, 0); g.lineTo(2.5, 0); g.stroke(); box(g, .5, .25, .8, .4, '#d9b98a'); circ(g, -1, .4, .24, '#3d3036'); }],
    boat_dry: [.7, g => { ship(g, 7, 2.3, '#6f96a6', '#d9cdb4', (g) => { box(g, -1.6, 0, .4, 1.7, '#a58a6a'); box(g, .4, 0, .4, 1.9, '#a58a6a'); }); for (const [x, y, c] of [[-2, .8, '#c9785a'], [-.4, .95, '#e2d2a6'], [1.2, .85, '#c9785a'], [1.9, -.6, '#e2d2a6']]) box(g, x, y, .6, .2, c); for (const x of [-2, 1.6]) for (const y of [-1.45, 1.45]) box(g, x, y, .25, .7, '#8a6a4c'); }],
    boat_sand: [.7, g => { ship(g, 6, 2, '#9a7a5e', '#c9a884', (g) => { box(g, .9, 0, .35, 1.6, '#8a6a50'); }); ov(g, -1.7, .35, 2, 1.25, '#ecd9ae'); ov(g, -.5, .8, 1.5, .6, '#ecd9ae'); for (const [x, y, r] of [[.2, -.3, .4], [.8, .3, .35], [-.4, -.2, .35], [1.3, .9, .4]]) circ(g, x, y, r, '#6f9f55'); for (const [x, y] of [[.3, -.4], [.9, .4], [1.4, .9]]) circ(g, x, y, .14, '#c88ad0'); }],
    boat_flower: [.7, g => { ship(g, 4.8, 1.8, '#4f9bb0', '#7a5a42', () => {}); for (let i = 0; i < 16; i++) { const a = i * 2.4, r = Math.sqrt((i + .5) / 16), x = Math.cos(a) * r * 1.6, y = Math.sin(a) * r * .55; circ(g, x, y, .2, '#6fa552'); circ(g, x + .05, y - .05, .13, i % 4 ? '#ffffff' : '#ffd45c'); } }],
    boat_sunk: [.7, g => { g.globalAlpha = .5; ship(g, 4.6, 1.7, '#5f7f7c', '#4f6f70', (g) => { box(g, -.4, 0, .35, 1.2, '#8aa39a'); }); g.globalAlpha = 1; box(g, 1.75, 0, .7, .5, '#a87848'); g.strokeStyle = 'rgba(235,250,250,.7)'; g.lineWidth = .1; g.beginPath(); g.ellipse(1.7, 0, .8, .6, 0, 0, 6.3); g.stroke(); }],
    boat_rib: [.7, g => { box(g, 0, 0, 8, .34, '#7d5a45'); for (let i = 0; i < 13; i++) { const x = (i - 6) * .58, w = 1.45 * Math.pow(1 - Math.pow(Math.abs(x) / 4.1, 2.4), .7); g.strokeStyle = 'rgba(48,38,56,.24)'; g.lineWidth = .2; g.beginPath(); g.moveTo(x + .15, -w + .2); g.lineTo(x + .15, w + .2); g.stroke(); g.strokeStyle = i % 3 ? '#a47a5e' : '#8f684f'; g.lineWidth = .17; g.beginPath(); g.moveTo(x, -w); g.lineTo(x, i === 9 ? .2 : w); g.stroke(); } }],
    rowboat: [.7,""")])
print('js188 ok')
