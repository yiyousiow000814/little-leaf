from pathlib import Path
import sys
from PIL import Image
import numpy as np

def measure(root):
    records = []
    for run in ("skybefore", "skyafter"):
        for p in sorted((root / run).glob("*-up.png")):
            # Top centre 60% x 25% of the elevated sky view, not the ground or facades.
            with Image.open(p) as im:
                w, h = im.size
                rgb = np.asarray(im.convert('RGB').crop((w//5,0,4*w//5,h//4)))
            means = np.mean(rgb,axis=(0,1))
            rgb_max = np.max(rgb,axis=2)
            records.append([run,p.stem,*(round(v,2) for v in means),int(rgb_max.min()),round(100*np.mean(rgb_max<=12),3)])
    return records

if __name__ == '__main__':
    print("run,shot,R,G,B,min_maxRGB,pct_all_channels_le12")
    for row in measure(Path(sys.argv[1])):
        print(','.join(map(str,row)))
