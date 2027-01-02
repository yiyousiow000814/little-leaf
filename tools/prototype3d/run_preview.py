"""Run the 3D café with its own renderer in a disposable imported project."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[1] / "game"


def run(godot, *options):
    if not (GAME / ".godot" / "imported").is_dir():
        raise SystemExit("Import game/ with Godot 4.6.3 before running the preview.")
    with tempfile.TemporaryDirectory(prefix="LittleLeaf3D-") as temp:
        project = Path(temp) / "game"
        project.mkdir()
        for item in GAME.iterdir():
            if item.is_file():
                shutil.copyfile(item, project / item.name)
        for name in ("assets", "data", "scripts", "shaders", "fallback", "prototype3d", ".godot"):
            shutil.copytree(GAME / name, project / name, ignore=shutil.ignore_patterns("editor", "shader_cache", "*.log"))
        subprocess.run(["git", "apply", "--whitespace=nowarn", str(HERE / "cafe-stage.patch")],
                       cwd=project, check=True)
        env = dict(os.environ, APPDATA=str(Path(temp) / "profile"),
                   LOCALAPPDATA=str(Path(temp) / "local"), XDG_DATA_HOME=str(Path(temp) / "data"))
        for k in ("APPDATA", "LOCALAPPDATA", "XDG_DATA_HOME"):
            Path(env[k]).mkdir()
        if "CAFE_OUT" not in env:
            env["CAFE_OUT"] = str(Path(temp) / "frames")
        return subprocess.call([godot, "--path", str(project), *options], env=env)


if __name__ == "__main__":
    sys.exit(run(*sys.argv[1:]))
