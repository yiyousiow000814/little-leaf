"""Inspect UE's cup lift and recessed basin from the Kitchen shot list."""
from CompareService import render
source='Kitchen-Wells.mp4'
clips=[(141,264,398,252,464), (660,750,148,170,912), (750,813,318,220,704), (1270,1320,230,140,832)]
graph=[]
args=[]
for j,(a,b,x,y,w) in enumerate(clips):
    args+=['-ss',str(a/30),'-i',source]
    graph.append(f'[{j}:v]trim=end_frame={b-a},setpts=N/(30*TB),crop={w}:{w*5//8}:{x}:{y},'
                 f'scale=1024:640:flags=lanczos,setsar=1[s{j}]')
n=2*sum(b-a for a,b,*_ in clips)
graph.append(''.join(f'[s{i}]' for i in range(len(clips)))+
             f'concat=n={len(clips)}:v=1:a=0,setpts=N/(15*TB),fps=30,tpad=stop_mode=clone:stop=1,'
             f'trim=end_frame={n}[movie]')
render(args,';'.join(graph),'Wells-Slow.mp4',n)
