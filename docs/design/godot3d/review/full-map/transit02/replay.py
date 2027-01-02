"""Recreate the tested overlays from fetched Git commits. Use a clean game at BASE."""
import subprocess
from pathlib import Path
import sys
import zipfile
BASE="3329fe35cd690b3de160eb9009c7c2703b0e7a96"
REFS={"feng":"1087ddec46ac4b9f736fe0b219ea118985849c06",
      "jiu":"6502f9b4313678c86c1369ff884adc47a04305a7",
      "ferry":"2b5cd8084f914760695c26e11b0bff7fb1d784e7"}
def git(*args):
    return subprocess.check_output(["git",*args])

def main(godot,out,verify):
    git("diff","--quiet",BASE,"--","game")
    out.mkdir(parents=True,exist_ok=False)
    for model,ref in REFS.items():
        paths=git("diff","--name-only","-z",BASE,ref).decode().strip("\0").split("\0")
        if len(paths)!=(12 if model=="ferry" else 13):
            raise ValueError(model)
        with zipfile.ZipFile(out/(model+".zip"),"w",zipfile.ZIP_DEFLATED) as z:
            for path in paths:
                if path.startswith("game/"):
                    z.writestr(path[5:],git("show",ref+":"+path))
    if verify:
        return
    for script,modes,kits in [("cars",["test","stock"],["feng","jiu"]),
                              ("boat",["test","stock"],["ferry"]),
                              ("night",["dusk"],["feng","jiu"]),
                              ("scan",["test","stock"],["ferry"]),
                              ("dash",["clock"],["jiu"])]:
        for mode in modes:
            for model in kits:
                args=[godot,"--path","game","--resolution","1920x1080","--windowed","--disable-vsync"]
                if model=="ferry":
                    args.extend(["--rendering-method","forward_plus"])
                args.extend(["--script",str(Path(__file__).resolve().with_name(script+".gd")),"--",out.as_posix(),mode,model])
                with (out/f"{script}-{mode}-{model}.log").open("wb") as f:
                    subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=300)
if __name__=="__main__":
    main(sys.argv[1],Path(sys.argv[2]).resolve(),"--verify" in sys.argv)
