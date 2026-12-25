"""Assemble UE/Godot captures. All cuts use frame numbers, both sources stay at 30 Hz."""
from pathlib import Path
import subprocess,shutil,sys,os
root=Path(__file__).resolve().parents[1]
out=root/'Saved/Review'
os.chdir(out)
ff=shutil.which("ffmpeg") or str(next((root/'Saved/VideoTools').glob('imageio_ffmpeg/binaries/ff*.exe')))
g="Godot-Service.mp4"
u="UE5-Walk-Service.mp4"
font="fontfile='C\\:/Windows/Fonts/msyh.ttc'"
def label(text,x,y,size,color='fff3ce',when=''):
    return f"drawtext={font}:text='{text}':x={x}:y={y}:fontsize={size}:fontcolor=0x{color}"+(f":enable='{when}'" if when else '')
def render(args,graph,output,frames):
    cmd=[ff,'-hide_banner','-loglevel','error','-y',*args,'-filter_complex',graph,'-map','[movie]','-an','-preset','fast','-threads','8','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',output]
    subprocess.run(cmd,check=True)
    data=subprocess.check_output([ff,'-v','error','-xerror','-progress','pipe:1','-i',output,'-f','null','-'],text=True)
    assert 'frame='+str(frames) in data.splitlines(),data[-300:]
    print(output,frames)
def full():
    # Equal native frame counts. No retiming, padding or movement of either timeline.
    graph=("[0:v]scale=960:600:flags=lanczos,setsar=1[a];"
           "[1:v]scale=960:600:flags=lanczos,setsar=1[b];"
           "[a][b]hstack=shortest=1,pad=1920:668:0:68:0x233e36,"
           "drawbox=958:68:4:600:0x233e36:fill,"+
           label("Godot    原版",32,15,28)+','+label("UE5    迁移版",992,15,28)+','+
           label("原速   /   同时开店",1665,19,23,'d5e8d7')+"[movie]")
    render(['-i',g,'-i',u],graph,'Walk-Service-Compare.mp4',4117)
# Left frame, right frame, length, crop origin on each native 1280x800 render, viewport width
# Both crops use identical time intervals and spatial coordinates.
cuts=[(a,a,n,l,l,w,title) for a,n,l,w,title in [
    (0,147,(354,116),864,'员工上岗'),
    (110,164,(98,126),608,'进门与落座'),
    (262,139,(300,180),576,'服务员接单'),
    (548,90,(692,224),480,'炉火与锅盖排汽'),
    (1698,140,(692,224),480,'收火与出餐'),
    (1810,140,(420,150),640,'取餐、转身与上菜'),
    (2013,160,(750,272),480,'升杯与注水'),
    (2160,192,(370,178),816,'取饮品与送杯'),
    (3168,150,(305,160),672,'离座、结账与收桌'),
    (3229,88,(346,209),448,'收杯与取盘'),
    (3290,204,(422,224),720,'送洗、清扫与入账'),
    (3460,162,(846,296),432,'水流与泡沫')]]
def details(output='Walk-Service-Events.mp4', rows=cuts, source=u):
    args=[]
    graph=''
    cap=[]
    frames=0
    for i,(a,b,n,l,r,w,title) in enumerate(rows):
        for k,(name,start,(x,y)) in enumerate([(g,a,l),(source,b,r)]):
            j=i*2+k
            args.extend(['-ss',f'{start/30:.7f}','-threads','2','-i',name])
            graph+=f'[{j}:v]trim=end_frame={n},setpts=N/(30*TB),crop={w}:{w*5//8}:{x}:{y},scale=768:480:flags=lanczos,setsar=1[p{j}];'
        graph+=f'[p{i*2}][p{i*2+1}]hstack[c{i}];'
        cap.append(label(title,'(w-tw)/2',14,23,'fff3ce',f'between(n,{frames},{frames+n-1})'))
        frames+=n
    graph+=''.join(f'[c{i}]' for i in range(len(rows)))+f'concat=n={len(rows)}:v=1:a=0,pad=1536:540:0:60:0x233e36,drawbox=766:60:4:480:0x233e36:fill,'
    graph+=','.join([label('Godot   原版',24,13,24,'deebd8'),label('UE5   迁移版',1318,13,24,'deebd8'),*cap])+'[movie]'
    render(args,graph,output,frames)
# The Godot camera stays fixed in orientation. UE orbits for line of sight.
# Frame cuts are on the same service actions, without time stretching.
def closeups():
    rows=[
        (548,0,90,680,464,'炉火与排汽'),
        (1698,90,140,680,464,'熄火、合盖与落盘'),
        (1873,230,70,640,442,'上菜亮光'),
        (2013,300,160,672,474,'升杯与注水'),
        (2259,460,70,640,442,'放杯'),
        (3236,566,34,640,438,'收杯魔法'),
        (3380,710,164,634,432,'空中书写与入账'),
        (3550,880,200,694,474,'水流与泡沫')]
    args=[]
    graph=[]
    titles=[]
    frames=0
    for i,(a,b,n,x,y,title) in enumerate(rows):
        for k,(name,start,framing) in enumerate([('Godot-FX.mp4',a,f'crop=624:390:{x-312}:{y-195}'),('LittleLeaf-UE5-Details.mp4',b,'crop=896:560:192:120')]):
            j=i*2+k
            args.extend(['-ss',f'{start/30:.7f}','-threads','2','-i',name])
            graph.append(f'[{j}:v]trim=end_frame={n},setpts=N/(30*TB),{framing},scale=768:480:flags=lanczos,setsar=1[f{j}]')
        graph.append(f'[f{2*i}][f{2*i+1}]hstack[pair{i}]')
        titles.append(label(title,'(w-tw)/2',13,25,'fff3ce',f'between(n,{frames},{frames+n-1})'))
        frames+=n
    strip=''.join(f'[pair{i}]' for i in range(len(rows)))
    graph.append(strip+f'concat=n={len(rows)}:v=1:a=0,pad=1536:540:0:60:0x233e36,drawbox=766:60:4:480:0x233e36:fill,'+
                 ','.join([label('Godot   原版',24,13,24,'deebd8'),label('UE5   多角度',1326,13,24,'deebd8'),*titles])+'[movie]')
    render(args,';'.join(graph),'FX-Compare.mp4',frames)
if __name__=='__main__':
    if '--test' in sys.argv:
        render(['-i',g,'-i',g],'[0:v][1:v]hstack,scale=960:300,trim=end_frame=2,pad=960:360:0:60:0x233e36,'+label('开店与送杯    UE5',24,12,24)+'[movie]','Label-test.mp4',2)
    elif "--fx" in sys.argv:closeups()
    else:
        details()
        full()
