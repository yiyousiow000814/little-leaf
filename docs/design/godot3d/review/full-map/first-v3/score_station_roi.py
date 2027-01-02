#!/usr/bin/env python3
"""Exact author ROI statistic with raw JSON output. No rendering, no image edits."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image
def blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def read_image(path):
    with Image.open(path) as im:
        size = im.size
        return np.asarray(im.convert("RGB").resize((1600,900),Image.Resampling.LANCZOS),dtype=float),size
def choose(a,k):
    r,g,b=a.T
    if k=="green":return a[(g>r+3)&(g>b+12)]
    if k=="pink":return a[(r>g+22)&(b>g+4)]
    if k=="blue":return a[b>r+15]
    return a
def three(im,spec):
    a=np.concatenate([im[int(y0*900):int(y1*900),int(x0*1600):int(x1*1600)].reshape(-1,3) for x0,y0,x1,y1 in spec["boxes"]])
    n=len(a); a=choose(a,spec["filter"]);m=len(a)
    if m<30:return None,m,n
    order=a[np.argsort(a@[.3,.59,.11])]
    v=[np.median(order[int(m*p):max(int(m*p)+5,int(m*(p+.2)))],0).tolist() for p in (.1,.4,.7)]
    return v,m,n
def main():
    p=argparse.ArgumentParser();p.add_argument("--qa",required=True,type=Path);p.add_argument("--reference",required=True,type=Path);p.add_argument("--image",required=True,action="append",type=Path);a=p.parse_args()
    q=json.loads(a.qa.read_text())["native_station"];sha=blob(a.reference.read_bytes())
    if sha!=q["author_design_png_git_blob"]:raise SystemExit("Exact author design PNG required; wrong Git blob "+sha)
    ref,size=read_image(a.reference);out={"reference":str(a.reference),"reference_git_blob":sha,"reference_original_size":size,"scoring":"author three-band, sRGB channel MAE; unrounded verdict; camera metadata must be checked separately","images":[]}
    for path in a.image:
        im,sz=read_image(path);row={"image":str(path),"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"original_size":sz,"strict_reference_resolution":sz==(1600,900),"items":[]}
        for s in q["roi"]:
            rv,rn,rt=three(ref,s);av,an,at=three(im,s)
            if rv is None:raise SystemExit("Reference ROI missing: "+s["id"])
            score=None if av is None else float(np.mean(np.abs(np.asarray(rv)-np.asarray(av))))
            row["items"].append({"id":s["id"],"target_band_medians":rv,"candidate_band_medians":av,"target_selected":rn,"target_total":rt,"candidate_selected":an,"candidate_total":at,"target_fraction":rn/rt,"candidate_fraction":an/at,"error_mae":score,"limit":s["max_mae"],"pass_numeric":score is not None and score<=s["max_mae"]})
        row["numeric_failures"]=sum(not x["pass_numeric"] for x in row["items"]);row["numeric_pass"]=row["numeric_failures"]==0;row["camera_settings_and_environment_verdict"]="External native witness required; numeric result alone not acceptance";out["images"].append(row)
    print(json.dumps(out,indent=2))
if __name__=="__main__":main()

