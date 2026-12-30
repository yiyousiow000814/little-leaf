"""Recover only the three original source models for local re-bakes."""
import subprocess as sp
from pathlib import Path

SOURCE = "21f3a51e80b4101a14d1ee64655c5613cf6cae75:docs/design/world/codex/共用/车打磨/小叶镇的车"
if __name__ == "__main__":
    dest = Path(__file__).resolve().parent / "source"
    for level in "近中远":
        model = f"车_{level}.glb"
        data = sp.check_output(["git", "-c", "gc.auto=0", "show", f"{SOURCE}/{model}"], cwd=dest)
        if data[:4] != b"glTF":
            raise ValueError(model)
        path = dest / model
        if path.exists():
            if path.read_bytes() != data:
                raise FileExistsError(path)
        else:
            path.write_bytes(data)
        print(model, len(data))
