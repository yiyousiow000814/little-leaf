"""Stage the five fixed-trajectory diagnostic arms outside the checkout."""
import hashlib
from pathlib import Path
import sys
import trace_live

HERE = Path(__file__).parent
ARMS = ("static", "simulation", "sprites", "presentation", "complete", "backdrop")


def replace(root, file, edits):
    p = root/file
    s = p.read_text()
    for old, new in edits:
        if s.count(old) != 1:
            raise ValueError((file, old, s.count(old)))
        s = s.replace(old, new)
    p.write_bytes(s.encode())


def prepare(source, target, profile="plain"):
    old = trace_live.TARGETS
    trace_live.TARGETS = {
        "main": "_process _animate_staff _tick_live_service",
        "rendering/illustrated_cafe": "update_motion _append_people _paint_rows _draw_staff_ground_rings _finish_native_objects",
        "rendering/asset_cafe": "_present_live _present_people painter_order character _paint_native_character _present_station _refresh_dining",
        "rendering/cafe_native_draw_node": "_draw configure submit_shape",
        "rendering/cafe_shape_2d": "_draw configure",
        "rendering/asset_terrain": "update",
        "world/ambient_road_traffic": "draw",
    }
    if profile == "plain":
        trace_live.TARGETS = {}
    try:
        trace_live.prepare(source, target)
    finally:
        trace_live.TARGETS = old
    inc = (HERE/"isolate.gd.inc").read_bytes()
    (target/"isolate.gd").write_bytes(inc)
    replace(target, "scripts/main.gd", [
        ("func _process(delta):", """var isolation=preload("res://isolate.gd").new()
func _process(delta):
	if isolation.advance(self):return""")])
    replace(target, "scripts/rendering/illustrated_cafe.gd", [
        ("\tupdate_motion(motion_delta)", """	if game.isolation.actors():
		if game.isolation.timing:game.isolation.motion+=1
		update_motion(motion_delta)"""),
        ("\t_update_cooking_motion(delta)", """	if icon_kind!="" or not is_instance_valid(game) or not game.isolation.timing or game.isolation.mode!="static":_update_cooking_motion(delta)"""),
        ("\t_update_street_pedestrians(delta)", """	if game.isolation.actors():_update_street_pedestrians(delta)
	elif game.isolation.mode!="static":road_traffic.advance(delta,origin,tile,render_view_rect())""")])
    replace(target, "scripts/rendering/asset_cafe.gd", [
        ("\t_draw_bus_stop_people(true)","\tif game.isolation.actors():_draw_bus_stop_people(true)"),
        ("\t_draw_bus_stop_people(false)","\tif game.isolation.actors():_draw_bus_stop_people(false)"),
        ("\t_draw_street_people(true,street_rows)","\t_draw_street_people(game.isolation.actors(),street_rows)"),
        ("\t_draw_staff_ground_rings(true)", "\tif game.isolation.actors():_draw_staff_ground_rings(true)"),
        ("\t_present_people()\n", """	if game.isolation.actors():_present_people()
	elif game.isolation.mode in ["sprites","backdrop"]:game.isolation.present(self)
""")])
    replace(target, "perf_web.gd", [
        (' guard.phase("warmup")',' game.isolation.load_run(game)\n guard.phase("warmup")'),
        (' guard.phase(phase)',' guard.phase("diagnostic")'),
        (' var last=Time.get_ticks_usec()', ''' var iso_arm=game.isolation
 iso_arm.timing=true
 report["setup_cpu_ms"]=[]
 var last=Time.get_ticks_usec()'''),
        ('  if live_artist:\n   # A stale', '''  if iso_arm.mode=="record":iso_arm.record(game,art)
  report.setup_cpu_ms.append(RenderingServer.get_frame_setup_time_cpu())
  if live_artist:
   # A stale'''),
        (' print("FINISH ",tick)', ''' iso_arm.timing=false
 report["isolation"]=iso_arm.stats()
 print("FINISH ",tick,report.isolation)'''),
        ('  if game:game.queue_free()','''  if iso_arm.mode=="record":
   set_process(false)
   game.process_mode=Node.PROCESS_MODE_DISABLED
   await iso_arm.bake(self)
  if game:game.queue_free()''')])
    stamp = target/"candidate.sha"
    stamp.write_bytes((stamp.read_text().strip()+"/isolate-"+str(profile)+"-"+hashlib.sha256(Path(__file__).read_bytes()+inc).hexdigest()).encode())


if __name__ == "__main__":
    prepare(*map(Path, sys.argv[1:3]), *sys.argv[3:])
