import json,collections;d=json.load(open('/tmp/h/seams.json'))
k=collections.defaultdict(list)
for b in d['没过']: k[b[0]].append(tuple(b[1:]))
for a,v in k.items(): print(a,len(v),v[:14])
