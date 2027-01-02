"""Record per-building ranges without changing the order of the survey streams.

All ranges are zero-based [start, count] in a single source file. Geometry
uses Vector3 vertices within each named group, collision uses Vector3 vertices
within the collision chunk, and lights index the metadata's lights array.
"""
import json
import numpy as np
from mesh import groups, collision


class Owners:
    def __init__(self):
        self._active = None
        self._owners = {}
        self._ranges = {}

    def begin(self, building, meta=None):
        key = str(building)
        if self._active is not None or key in self._owners:
            raise ValueError(f"Overlapping or duplicate owner {key}")
        self._active = key
        self._first = {name: len(faces) for name, faces in groups.items()}
        self._collision = len(collision)
        self._lights = len(meta['lights']) if meta is not None else 0

    def end(self, building, meta=None):
        key = str(building)
        if self._active != key:
            raise ValueError(f"Expected owner {self._active}, got {key}")
        self._active = None
        lights = len(meta['lights']) if meta is not None else 0
        self._owners[key] = {
            'groups': {},
            'collision': [3*self._collision, 3*(len(collision)-self._collision)],
            'lights': [self._lights, lights-self._lights],
        }
        for name, faces in groups.items():
            start = self._first.get(name, 0)
            if len(faces) > start:
                self._ranges.setdefault(name, []).append((key, start, len(faces)))

    def write(self, path, meta):
        if self._active is not None:
            raise ValueError(f"Unfinished owner {self._active}")
        emitted = dict(meta['groups'])
        for name, spans in self._ranges.items():
            count = emitted.get(name, 0)
            if not count:
                continue
            faces = groups[name]
            # Whole groups need only the actual exported size. For a shared
            # group apply exactly the float32 test used by both mesh writers.
            prefix = None
            whole = len(spans) == 1 and spans[0][1:] == (0, len(faces))
            if len(faces) != count and not whole:
                verts = np.asarray(faces, '<f4')[:, :3, [0, 2, 1]]
                valid = np.linalg.norm(np.cross(verts[:,1]-verts[:,0],
                                                verts[:,2]-verts[:,0]), axis=1) > .000001
                prefix = np.concatenate(([0], np.cumsum(valid)))
                if prefix[-1] != count:
                    raise ValueError(f"Ownership disagrees with exported {name}")
            for key, start, end in spans:
                if start == 0 and end == len(faces):
                    end = count
                elif prefix is not None:
                    start, end = int(prefix[start]), int(prefix[end])
                if not 0 <= start <= end <= count:
                    raise ValueError(f"Owner {key} outside exported {name}")
                if end > start:
                    self._owners[key]['groups'][name] = [3*start, 3*(end-start)]
        path.write_text(json.dumps({'version': 1, 'owners': self._owners}, indent=1),
                        encoding='utf-8', newline='\n')
