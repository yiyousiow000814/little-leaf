# js190: 樱花小镇, the big round copper roofs
import sys
p=sys.argv[1]
def ed(f,L):
    s=open(p+'/'+f,encoding='utf8').read()
    for a,b in L: assert s.count(a)==1,(f,a[:60],s.count(a));s=s.replace(a,b)
    open(p+'/'+f,'w',encoding='utf8').write(s)
ed('paint.js',[("      if (n === '八面的尖瓦顶') {","""      if (/^圆滑的铜顶/.test(n)) {                               // smooth copper, light in the middle and darker to the eaves, a seam now and then
        const L = ax >= ay, A = (u, v) => L ? I(u, v) : I(v, u), F = [.8, .9, 1, 1.07, 1.12, 1.08, 1, .92, .84, .74], l = Math.max(ax, ay); F.forEach((f, i) => face([A(0, i / 10), A(1, i / 10), A(1, (i + 1.04) / 10), A(0, (i + 1.04) / 10)], tint(c, f)));
        if (k > 3) for (let i = 1, N = Math.max(4, Math.round(l / 1.5)); i < N; i++) line([A(i / N, 0), A(i / N, 1)], 'rgba(62,104,92,.28)', .07); face(P, null, 'rgba(70,96,88,.75)');
        if (/小气窗/.test(n)) for (let i = 1, N = Math.max(4, Math.round(l / 2.6)); i < N; i++) { const q = A(i / N, .5), o = .5 / l, z = .55 / Math.min(ax, ay); face([A(i / N - o, .5 - z), A(i / N + o, .5 - z), A(i / N + o, .5 + z), A(i / N - o, .5 + z)], '#f3ead6', '#7f9f95'); if (i % 3 === 1) disc(q[0] + .6, q[1] - .7, 1, 'rgba(255,255,255,.35)'); }
        continue;
      }
      if (n === '八面的尖瓦顶') {""")])
print('js190 ok')
