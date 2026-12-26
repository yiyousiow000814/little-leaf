# text of the character thread: the people are people, no paw prints
_n72=0
for p in W['pois']:
    if '爪印' in p.get('d',''): p['d']=p['d'].replace('饼上有一个爪印','饼上有一个手印');_n72+=1
print('poi texts',_n72,[(p['n'],p['d']) for p in W['pois'] if any(k in p.get('d','') for k in('爪','尾巴','耳朵','小熊','兔子','狐狸'))])
