# (only when list86 ran without list84) the slope into the red quarry
exec('\n'.join(open('/tmp/h/list84.py').read().split('\n')[1:5]))
for a in AR:
    if a.get('t')=='下到采石坑的斜路' and a['g'].is_empty: a['g']=LineString(_s84((15216,7046,-.1,1),(15206,7066,-.95,.3),14)).buffer(2.2,cap_style=2);print('slope',round(a['g'].area))
