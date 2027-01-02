# 贝壳岛: the van on the pier no longer stands in the heap of shells
for n in range(len(PT)-1,-1,-1):
    if PT[n][0]=='shellheap' and math.hypot(PT[n][1]-5773.5,PT[n][2]-15812.4)<1.5: del PT[n];print('heap beside the van gone')
