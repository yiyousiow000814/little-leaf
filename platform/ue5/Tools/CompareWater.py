"""Two UE camera passes and the source Godot service, native 30 fps."""
from CompareService import render,label,ff
import subprocess

def capture(take, frames, title):
    source='../Screenshots/WindowsEditor/'+take+'-%04d.png'
    render(['-framerate','30','-start_number','132','-i',source],
           f'[0:v]trim=end_frame={frames},setpts=N/(30*TB)[movie]',
           title,frames)

if __name__=='__main__':
    capture('Kitchen',338,'UE5-Water-Kitchen.mp4')
    capture('WaterMatch',160,'UE5-Water-Iso.mp4')
    view='trim=end_frame=160,setpts=N/(30*TB),crop=672:520:248:240'
    render(['-ss',f'{2012/30:.7f}','-i','Godot-FX.mp4','-i','UE5-Water-Iso.mp4'],
           f'[0:v]{view}[g];[1:v]{view}[u];[g][u]hstack=shortest=1,pad=1344:580:0:60:0x233e36,'
           'drawbox=670:60:4:520:0x233e36:fill,'+
           label("Godot    原版",24,14,25)+','+label("UE5    新版",698,14,25)+'[movie]',
           'Water-Compare.mp4',160)


    subprocess.run([ff,'-loglevel','error','-y','-i','Water-Compare.mp4','-vf',
                    "select='eq(n,2)+eq(n,98)+eq(n,146)',tile=1x3",
                    '-frames:v','1','Water-Stills.png'],check=True)
