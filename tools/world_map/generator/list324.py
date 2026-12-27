# four new people of 星川 (user, 2026-12-28 00:10)
_w4={('西二番',17):'微微',('东一番',31):'安可',('海滨步道',22):'弯弯',('剧场街',34):'阿拍'}
for b in BL:
    n=_w4.get(tuple(b['a'])) if b.get('a') else None
    if n and n not in(b.get('who') or []): b['who']=(b.get('who') or [])+[n];print('324',b['a'],b['who'])
