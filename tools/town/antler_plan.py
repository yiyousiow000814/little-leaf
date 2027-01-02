"""Supply the interior pendant sampler with the actual glass roof, not a flat ceiling."""
def normalize(h, slug):
    if slug != 'antler':
        return h
    outside = h['外观']
    roof = outside['屋顶']
    if '高度表' in roof:
        return h
    assert roof['形'] == '两面坡' and roof['瓦'] == 'gls'
    w, d = h['宽']/2, h['深']
    table = {'u': [-w, w], 'v': [0, d/2, d],
             '高': [[roof[key]]*2 for key in ('檐口', '脊高', '檐口')]}
    return dict(h, 外观=dict(outside, 屋顶=dict(roof, 高度表=table, 厚=.065)))
