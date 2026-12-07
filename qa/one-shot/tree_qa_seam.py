from pathlib import Path
import sys
f=Path(sys.argv[1])/'scripts/rendering/illustrated_cafe.gd'
b=f.read_bytes()
nl=b'\r\n' if b'\r\n' in b else b'\n'
o=b'\t\tvar ground:Vector2=tree.ground'+nl
assert b.count(o)==1
delta="\t\tif tree.id==\"street_oak\" and has_meta(\"qa_oak\"):\n\t\t\tground=get_meta(\"qa_oak\")\n\t\t\tif bool(get_meta(\"qa_hide_oak\",false)):continue\n".encode().replace(b'\n',nl)
f.write_bytes(b.replace(o,o+delta))
