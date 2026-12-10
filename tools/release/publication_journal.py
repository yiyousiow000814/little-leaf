"""Persist a provider receipt without truncating the last recorded state."""

import os
from pathlib import Path
from tempfile import NamedTemporaryFile


class UnknownDelivery(RuntimeError):
    """A provider write may have succeeded without a usable confirmation."""


def write_receipt(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = None
    try:
        with NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}-", suffix=".tmp", delete=False) as stream:
            pending = Path(stream.name)
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        pending.replace(path)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)
