# the last stops face to face on short streets: one side keeps the painted place and the shelter, the other side has only the sign
import collections
_n71=collections.Counter()
for at in((25671,9797),(25381,9797),(21153,13307),(21120,12934),(3353,7685),(15579,8453)):
    b=sorted((math.dist(p[1:3],at),i) for i,p in enumerate(PT) if p[0]=='busbox' and math.dist(p[1:3],at)<16)
    if len(b)<2: _n71['one only']+=1;continue
    j=b[1][1];q=PT[j];o=PT[b[0][1]]
    s=[(math.dist(p[1:3],q[1:3]),i) for i,p in enumerate(PT) if p[0][:3]=='bs_' and math.dist(p[1:3],q[1:3])<9 and math.dist(p[1:3],q[1:3])<math.dist(p[1:3],o[1:3])]
    if s: i=min(s)[1];PT[i]=('bs_pole',*PT[i][1:]);_n71['sign']+=1
    PT.pop(j);_n71['place taken out']+=1
print('short streets',dict(_n71))
