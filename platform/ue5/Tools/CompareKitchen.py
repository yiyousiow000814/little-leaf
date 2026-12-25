"""Same-clock 30 Hz inspection, from normal-view -LeafService PNGs and reference capture."""
import CompareService as c
import subprocess
segments = [(1808,132), (2012,338), (3235,850)]
def assemble():
    source=c.root/'Saved/Screenshots/WindowsEditor'
    cmd=[c.ff,'-y','-loglevel','error','-xerror','-f','image2pipe','-framerate','30','-c:v','png','-i','-',
         '-an','-c:v','libx264','-preset','fast','-threads','8','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart','Kitchen-Native.mp4']
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for a,n in segments:
            for i in range(a,a+n):
                proc.stdin.write((source/f'Service-{i:04d}.png').read_bytes())
        proc.stdin.close()
        if proc.wait(): raise RuntimeError('Kitchen native encode failed')

def contacts():
    # Frame ranges in the kitchen capture. Each native frame lasts two ticks.
    shots=[(13,45,244,212,736), (147,251,380,242,512), (256,291,196,240,800),
           (380,451,374,200,688), (476,522,294,232,672), (674,697,310,254,688),
           (723,802,290,204,736), (1007,1056,204,286,800), (1280,1320,292,182,768)]
    args=[]
    chains=[]
    for j,(a,b,x,y,w) in enumerate(shots):
        args.extend(['-ss',str(a/30),'-threads','2','-i','LittleLeaf-UE5-Kitchen.mp4'])
        chains.append(f'[{j}:v]trim=end_frame={b-a},setpts=N/(30*TB),crop={w}:{w*5//8}:{x}:{y},'
                      f'scale=1024:640:flags=lanczos,setsar=1[s{j}]')
    chains.append(''.join(f'[s{i}]' for i in range(len(shots)))+
                  f'concat=n={len(shots)}:v=1:a=0,setpts=N/(15*TB),fps=30,tpad=stop_mode=clone:stop=1,'
                  f'trim=end_frame={2*sum(b-a for a,b,*_ in shots)}[movie]')
    c.render(args,';'.join(chains),'Kitchen-Hands.mp4',2*sum(b-a for a,b,*_ in shots))

if __name__=='__main__':
    if '--hands' in c.sys.argv:
        contacts()
        raise SystemExit
    if '--cuts' not in c.sys.argv:assemble()
    rows=[]
    b=0
    for a,n,l,w,title in [
        (1808,47,(638,216),496,'炉灶取餐'),
        (1855,85,(344,140),784,'端盘与上菜'),
        (2012,160,(704,246),560,'按键、注水与取杯'),
        (2172,82,(338,122),880,'端水回桌'),
        (2254,96,(344,206),496,'送水与收托盘'),
        (3235,60,(326,198),496,'收杯、双手取碟'),
        (3295,130,(300,124),976,'送碟到水槽'),
        (3425,50,(800,292),480,'放碟'),
        (3475,610,(830,320),448,'洗碗与冲净')]:
        rows.append((a,b,n,l,l,w,title))
        b+=n
    assert b==1320
    assert [f for a,r,n,*_ in rows for f in range(a,a+n)]==[f for a,n in segments for f in range(a,a+n)]
    c.details('Kitchen-Compare.mp4',rows,'Kitchen-Native.mp4')
