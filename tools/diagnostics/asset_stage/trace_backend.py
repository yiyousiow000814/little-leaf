"""Nested CPU and child creation diagnostics. Never use traced frames for timing."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import statistics as st
import subprocess

import stage

TRACE = """extends RefCounted
static var rows={}
static var stack=[]
static var times=[]
static var nested=[]
static func begin(key):
 stack.append(key)
 nested.append(0)
 times.append(Time.get_ticks_usec())
static func end():
 var span=Time.get_ticks_usec()-times.pop_back()
 var key=stack.pop_back()
 var inner=nested.pop_back()
 if not nested.is_empty():nested[-1]+=span
 if not rows.has(key):rows[key]=[0,0,0]
 rows[key][0]+=1
 rows[key][1]+=span
 rows[key][2]+=span-inner
static func take():
 var value=rows
 rows={}
 return value
"""


def instrument(d):
    (d / "trace575.gd").write_text(TRACE, encoding="utf-8")
    for file, methods in [
        ('scripts/main.gd', ['_process', '_animate_staff', '_assign_service_job']),
        ('scripts/rendering/illustrated_cafe.gd', ['update_motion', '_draw', '_draw_staff_ground_rings', 'character',
                                                  '_paint_native_character', 'retain_native_body_group',
                                                  '_paint_furniture_body', '_draw_wall_slice']),
        ('scripts/rendering/asset_cafe.gd', ['_select_layout', '_draw_wall_slice', '_submit_plane',
                                            '_paint_native_character', '_draw_floor_mess', '_draw_world_bubble']),
    ]:
        p = d / file
        s = p.read_text()
        for name in methods:
            line = next((l for l in s.splitlines() if l.startswith('func ' + name + '(')))
            args = re.sub('Vector2\\([^)]*\\)', 'null', line).split('(', 1)[1].split(')')[0]
            pars = ', '.join((re.split('[=:]', x)[0].strip() for x in args.split(',')))
            impl = 'inner575_' + name
            key = 'plane_slice' if file.endswith('asset_cafe.gd') and name == '_draw_wall_slice' else name
            if file.endswith('asset_cafe.gd') and name == '_paint_native_character':
                key = 'present'
                impl = 'live_present'
            result = name in ('_paint_native_character', 'retain_native_body_group')
            body = [line, '\tpreload("res://trace575.gd").begin("' + key + '")', '\t' + ('var value=' if result else '') + impl + '(' + pars + ')', '\tpreload("res://trace575.gd").end()']
            if result:
                body += ['\treturn value']
            body += ['', line.replace('func ' + name, 'func ' + impl)]
            s = s.replace(line, '\n'.join(body), 1)
        p.write_bytes(s.encode())
    p = d / 'scripts/rendering/cafe_native_draw_node.gd'
    s = p.read_text()
    s = s.replace('func _child_at_cursor', 'static var child_builds := 0\n\nfunc _child_at_cursor')
    s = s.replace('\t\tvar child = script.new()', '\t\tchild_builds += 1\n\t\tvar child = script.new()')
    p.write_bytes(s.encode())
    p = d / 'perf_web.gd'
    s = p.read_text()
    s = s.replace('var phase="timing" if job in ["M","E"] else "diagnostic"', 'var phase="diagnostic"')
    s = s.replace(' var plane_frames=0', ''' var plane_frames=0
 report["nested"]=[]
 var cls=preload("res://scripts/rendering/cafe_native_draw_node.gd")
 var previous_builds=cls.child_builds
 report["build_counts"]=[]
 preload("res://trace575.gd").take()''')
    s = s.replace('  if live_artist:\n   #', '''  report.build_counts.append(cls.child_builds-previous_builds)
  previous_builds=cls.child_builds
  report.nested.append(preload("res://trace575.gd").take())
  if live_artist:
   #''')
    p.write_bytes(s.encode())
    (d / 'candidate.sha').write_text('trace-only/' + hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    if 'report.nested.append' not in s or 'var phase="diagnostic"' not in s:
        raise ValueError("Changed trace insertion site")


def trace(project, root, engine):
    if root.is_relative_to(stage.ROOT):
        raise ValueError("Use a fresh directory outside the checkout")
    root.mkdir(parents=True)
    d = root / "project"
    shutil.copytree(project, d, ignore=shutil.ignore_patterns("export_templates", ".godot"))
    instrument(d)
    for job in ["import", "WM", "packets_compiled_persistent_cast_planes_WM", "bundled_packets_compiled_persistent_cast_planes_WM",
                "WLM", "packets_compiled_persistent_cast_planes_WLM", "bundled_packets_compiled_persistent_cast_planes_WLM"]:
        out = root / job
        profile = out / "profile"
        profile.mkdir(parents=True)
        env = dict(os.environ, PERF_SCENE=job, PERF_OUTPUT=str(out))
        for key in ("APPDATA", "LOCALAPPDATA", "HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME", "XDG_DATA_HOME"):
            env[key] = str(profile)
        flags = ["--headless", "--import"] if job == "import" else [
            "--resolution", "1360x880", "--audio-driver", "Dummy", "--fixed-fps", "60", "--disable-vsync"]
        log = out / "engine.log"
        with log.open("wb") as stream:
            subprocess.run([engine, "--path", d, *flags], env=env, check=True, stdout=stream,
                           stderr=subprocess.STDOUT, timeout=180)
        if "ERROR:" in log.read_text(errors="replace"):
            raise ValueError(str(log))
        if job == "import":
            continue
        data = json.loads((out / "result.json").read_bytes())
        samples = data["nested"]
        counts = data["build_counts"]
        if data["errors"] or len(samples) != 150 or len(counts) != 150:
            raise ValueError("Incomplete trace")
        costs = {}
        for key in sorted(set().union(*samples)):
            calls, incl, own = zip(*(row.get(key, [0, 0, 0]) for row in samples))
            costs[key] = [round(st.mean(calls), 2), round(st.mean(incl)/1000, 3), round(st.mean(own)/1000, 3)]
        print(job, "child builds", sum(counts), "max", max(counts), costs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Prepared stage.py output's stage directory")
    parser.add_argument("output", type=Path)
    parser.add_argument("--engine", default=os.environ.get("GODOT_BIN", "godot"))
    args = parser.parse_args()
    trace(args.project.resolve(), args.output.resolve(), args.engine)
