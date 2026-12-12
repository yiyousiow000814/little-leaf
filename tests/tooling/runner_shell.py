"""Select the local Bash for offline runner-shell fixtures."""
import os
from pathlib import Path
import shutil


def local_bash():
    if os.name != "nt":
        return shutil.which("bash")
    # System32/bash.exe can be a WSL relay with no Linux distribution.
    git = shutil.which("git")
    if git:
        candidate = Path(git).resolve().parents[1] / "bin/bash.exe"
        if candidate.is_file():
            return str(candidate)
    return None
