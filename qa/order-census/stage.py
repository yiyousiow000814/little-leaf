from pathlib import Path
import sys, subprocess
g=Path(sys.argv[1]); stock=g/'scripts/rendering/illustrated_cafe.gd'
assert subprocess.check_output(('git','hash-object',str(stock)),text=True).strip()=='c9d1e504a697bf66e50932fe473f1a7daeca6965'
s=stock.read_bytes()
def after(needle,lines):
 global s
 n=needle.encode()
 assert s.count(n)==1,needle
 end=s.index(n)+len(n)
 nl=b'\r\n' if s[end:end+2]==b'\r\n' else b'\n'
 assert s[end:end+len(nl)]==nl
 at=end+len(nl)
 s=s[:at]+(nl.join(x.encode() for x in lines)+nl)+s[at:]
after('extends Node2D',['var qa_order_key: String = ""','var qa_order_rows: Dictionary = {}','var qa_order_enabled: bool = false','var qa_order_generation: int = -1'])
after('\tcanvas_stream.begin(self,use_command_retention and use_retained_geometry and is_instance_valid(game) and icon_kind=="" and material==null and not use_parent_material and clip_children==CanvasItem.CLIP_CHILDREN_DISABLED)', ['\tif qa_order_enabled:', '\t\tqa_order_rows = {}','\t\tqa_order_generation = canvas_stream.frame_id'])
def mark_call(needle,expr):
 global s
 n=needle.encode(); assert s.count(n)==1,n
 at=s.index(n); tabs=n[:len(n)-len(n.lstrip(b'\t'))]; end=s.index(b'\n',at); nl=b'\r\n' if s[end-1:end]==b'\r' else b'\n'
 s=s[:at]+tabs+b'if qa_order_enabled: qa_order_key = '+expr.encode()+nl+s[at:end+1]+tabs+b'if qa_order_enabled: qa_order_key = ""'+nl+s[end+1:]
mark_call('\t\tcharacter(Vector2.ZERO,int(actor.id if is_guest else actor.appearance),false,pose.blend>.02,false,"walking",0,Vector2(18,-28),heading,"none","none",pose)', '"street|"+key')
mark_call('\t\tcharacter(Vector2.ZERO,actor.appearance,false,pose.blend>.02,false,"walking",0,Vector2(18,-28),heading,"none","none",pose)', '"bus|"+str(actor.key)+("|under" if under_roof else "|outside")')
mark_call('\t\t\tcharacter(Vector2.ZERO,int(e.get("index",d.get("id",1))),e.type=="staff",moving,seated,action,progress,reach,direction,payload,str(d.get("art_tool","none")),pose,str(d.get("art_role",d.get("role","chef"))))', '"inside|"+key+("|reach" if bool(e.get("reach_overlay",false)) else "|body")')
n=b'\tnode.configure(self, callback, appearance, placement)'
assert s.count(n)==1
at=s.index(n); end=s.index(b'\n',at); nl=b'\r\n' if s[end-1:end]==b'\r' else b'\n'
line=lambda x:nl.join(z.encode() for z in x.split('\n'))+nl
s=s[:at]+line('''	var qa_relevant: bool = qa_order_enabled and not shape.is_empty() and shape[0] == "character"
	var qa_before_revision: int = node.paint_revision if qa_relevant else -1
	var qa_before_draw: int = node.draw_count if qa_relevant else -1''')+s[at:end+1]+line('''	if qa_relevant:
		var qa_id: String = qa_order_key
		if qa_id == "" or qa_order_rows.has(qa_id):
			qa_id = "!unqualified|"+str(order)
		qa_order_rows[qa_id] = [order, node, appearance.duplicate(true), placement,
			qa_before_revision, node.paint_revision, qa_before_draw]''')+s[end+1:]
target=g/'qa_order_census.gd'
assert not target.exists()
stock.write_bytes(s)
fixture=Path(sys.argv[2]).read_text()
assert fixture.count("func build_fixture()->bool:")==1
Path(target).write_text(Path(sys.argv[3]).read_text()+"\n"+fixture)

