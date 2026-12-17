"""Create an isolated direct-swap Godot Web benchmark export."""
import hashlib
from pathlib import Path
import shutil
import sys

# Limit this experiment to the tested single-threaded Web template.
TEMPLATE_SHA256 = "cabf68a1a67bf83f1aec4570fe0bd31d3f416efa6a79f02bba192adc409cda26"
ANCHOR = b"var contextHandle=GL.createContext(canvas,contextAttributes);return contextHandle"
DIRECT = (
    b'if(canvas.id==="canvas"&&contextAttributes.explicitSwapControl&&'
    b'contextAttributes.majorVersion===2){contextAttributes.renderViaOffscreenBackBuffer=false;'
    b'contextAttributes.preserveDrawingBuffer=false}'
)


def export(source: Path, target: Path) -> None:
    if target.exists() or source.resolve() in target.resolve().parents:
        raise ValueError("Choose a new directory outside the source Web export")
    glue = (source / "index.js").read_bytes()
    if hashlib.sha256(glue).hexdigest() != TEMPLATE_SHA256 or glue.count(ANCHOR) != 1:
        raise ValueError("Unsupported Web template")
    if any(source.rglob("index.js.gz")) or any(source.rglob("index.js.br")):
        raise ValueError("Use an uncompressed Web export")
    shutil.copytree(source, target)
    (target / "index.js").write_bytes(glue.replace(ANCHOR, DIRECT + ANCHOR))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python web52_direct.py SOURCE_WEB NEW_WEB")
    export(Path(sys.argv[1]), Path(sys.argv[2]))
