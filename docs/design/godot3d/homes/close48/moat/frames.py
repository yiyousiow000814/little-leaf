from PIL import Image
import csv, numpy as np,sys
from pathlib import Path
def run(folder):
    with (folder/'frames.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(('view','x0','y0','x1','y1','frames','px','changed','peak_delta','p99_delta'))
        for key,box in [('spill',(80,307,325,594)),('walk',(730,565,950,871)),('walk',(324,775,781,877)),('ramp',(575,710,780,865))]:
            stack=np.stack([np.asarray(Image.open(folder/f"{key}{j}.png").convert('RGB').crop(box),dtype=np.int16) for j in range(8)])
            amp=np.ptp(stack,axis=0).max(-1)
            w.writerow([key,*box,len(stack),amp.size,np.count_nonzero(amp),np.max(amp),np.percentile(amp,99)])
if __name__=='__main__':
    run(Path(sys.argv[1]))
