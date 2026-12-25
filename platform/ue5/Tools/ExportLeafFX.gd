extends SceneTree
# Run in an isolated checkout of the native Little Leaf game. Never load a player profile.
const Wash=preload("res://scripts/rendering/cafe_sink_wash_art.gd")
const Stove=preload("res://scripts/rendering/asset_stove.gd")
const Reader=preload("res://scripts/rendering/stove_part_reader.gd")
class Recorder extends Node2D:
    var values=[]
    func line(a,b,c,w):values.append_array([a.x,a.y,b.x,b.y,w,c.r,c.g,c.b,c.a])
    func ellipse(at,r,c):values.append_array([at.x,at.y,r.x,r.y,0.,c.r,c.g,c.b,c.a])
var file:FileAccess
var dest:String
func floats(arr):file.store_buffer(PackedFloat32Array(arr).to_byte_array())
func cell(page:int,r:Rect2,b:Rect2,anchors={}):
    file.store_32(page)
    var tip=anchors.get("tip",Vector2.ZERO)
    var cap=anchors.get("cap",Vector2.ZERO)
    floats([r.position.x,r.position.y,r.size.x,r.size.y,b.position.x,b.position.y,b.size.x,b.size.y,tip.x,tip.y,cap.x,cap.y])
func atlas():
    var path="res://assets/effects/"
    DirAccess.copy_absolute(ProjectSettings.globalize_path(path+"CupRecall.png"),dest+"FxCup.png")
    var ex=bytes_to_var(FileAccess.get_file_as_bytes(path+"daybook/daybook-exchange.frames"))
    assert(ex.pages.size()==1)
    var slots=["upper","lower","pen","pen_glint","lower_glint","upper_glint","toss_glint","tender_glint"]
    for turn in 4:
        var data=bytes_to_var(FileAccess.get_file_as_bytes(path+"daybook/daybook-entry-t%d.frames"%turn))
        assert(data.pages.size()==1)
        for page in [data.pages[0],ex.pages[0]]:
            var png=FileAccess.open(dest+("FxEntry%d.png"%turn if page==data.pages[0] else "FxExchange.png"),FileAccess.WRITE)
            png.store_buffer(page.png)
            png.close()
        for tick in range(0,482,2):
            var entry=tick>=96
            var page=(data if entry else ex).pages[0]
            var frame=data.assets[0].directions[turn].entry.steps[(tick-96)/2] if entry else ex.assets[0].directions[turn].exchange.steps[tick/2]
            var layers=frame.layers.filter(func(l):return l.slot in slots)
            file.store_32(layers.size())
            for layer in layers:
                var c=page.cells[layer.cell]
                var shift=[Vector2(-2,5),Vector2(-4,0),Vector2(4,0),Vector2(2,5)][turn] if tick>=174 else Vector2.ZERO
                var b=Rect2(shift-c.pivot/c.pixels_per_unit,c.region.size/c.pixels_per_unit)
                var anchors={}
                for k in c.anchors:anchors[k]=b.position+c.anchors[k]/c.pixels_per_unit
                if layer.slot=="tender_glint":
                    for other in frame.layers:
                        if other.slot=="pouch":
                            var p=page.cells[other.cell]
                            b.position-=(p.anchors.center-p.pivot)/p.pixels_per_unit
                file.store_32(slots.find(layer.slot))
                cell(turn if entry else 4,c.region,b,anchors)
    var src=FileAccess.open("res://assets/furniture/kitchen/crew/stove_detail.bin",FileAccess.READ)
    var frames={}
    while src.get_position()<src.get_length():
        var row=Reader.next(src)
        if row[0].begins_with("rim") or row[0].begins_with("lip"):frames[row[0]]=row
    var sheet=Image.create(2048,2048,false,Image.FORMAT_RGBA8)
    var x=4
    var y=4
    var h=0
    for prefix in ["rim","lip"]:
        for j in 7:
            var row=frames[prefix+str(j)]
            var image=row[2]
            image.clear_mipmaps()
            image.convert(Image.FORMAT_RGBA8)
            var size=image.get_size()
            if x+size.x+4>2048:
                x=4
                y+=h+8
                h=0
            assert(y+size.y+4<=2048)
            sheet.blit_rect(image,Rect2i(Vector2i.ZERO,size),Vector2i(x,y))
            var b=row[1]
            b.position-=Vector2(0,-25)
            cell(5,Rect2(Vector2(x,y),size),b)
            if j==3:print(prefix," ",b)
            x+=size.x+8
            h=max(h,size.y)
    sheet.fix_alpha_edges()
    sheet.save_png(dest+"FxSteam.png")
# The running game binds these Blender frames over the base stove before drawing.
# Keep the real UE vessel. Only carry over the mist and blue gas from composite cells.
func stove_atlas():
    assert(FileAccess.get_sha256(Stove.PACK)==Stove.SHA256)
    var f=Stove.AssetFrames.new()
    assert(f.load_pack(bytes_to_var(FileAccess.get_file_as_bytes(Stove.PACK))))
    assert(Stove._bind_details(f))
    var sheet=Image.create(4096,4096,false,Image.FORMAT_RGBA8)
    var x=4
    var y=4
    var h=0
    var keys=[]
    for i in range(1,44):keys.append("t0-ports-%02d"%i)
    for part in ["vent","heat"]:
        for turn in 4:
            for i in (26 if part=="vent" else 24):keys.append("t%d-%s-%02d"%[turn,part,i])
    for key in keys:
        var c=f.cells[key]
        var im=c.texture.diffuse_texture.get_image() if c.texture is CanvasTexture else c.texture.get_image()
        im=im.get_region(c.region)
        im.clear_mipmaps()
        im.convert(Image.FORMAT_RGBA8)
        if "ports" not in key:
            var px=im.get_data()
            var heat="heat" in key
            for k in range(0,px.size(),4):
                if px[k+3]==0:continue
                var mist=px[k]>=250 and px[k+1]>=244 and px[k+2]>=224 and px[k]-px[k+2]>=16 and px[k+2]<=238
                var gas=heat and px[k+2]>200 and px[k+1]>107 and px[k]<184
                if not (mist or gas):px[k+3]=0
            im.set_data(im.get_width(),im.get_height(),false,Image.FORMAT_RGBA8,px)
        var size=im.get_size()
        if x+size.x+4>4096:
            x=4
            y+=h+8
            h=0
        assert(y+size.y+4<=4096)
        sheet.blit_rect(im,Rect2i(Vector2i.ZERO,size),Vector2i(x,y))
        var b=c.bounds
        b.position-=Stove.BURNER
        cell(7,Rect2(Vector2(x,y),size),b)
        x+=size.x+8
        h=max(h,size.y)
    sheet=sheet.get_region(Rect2i(0,0,4096,y+h+4))
    sheet.fix_alpha_edges()
    assert(sheet.save_png(dest+"FxStoveB.png")==OK)
func water_atlas():
    var path="res://assets/furniture/kitchen/"
    assert(DirAccess.copy_absolute(ProjectSettings.globalize_path(path+"Pour.png"),dest+"FxPour.png")==OK)
    var sheet:Image
    var size:Vector2i
    for i in 18:
        var key="Lift%d"%(i+1) if i<16 else ("Glass0" if i==16 else "Glass16")
        var im=Image.load_from_file(ProjectSettings.globalize_path(path+key+".png"))
        im.convert(Image.FORMAT_RGBA8)
        if i==0:
            size=im.get_size()
            sheet=Image.create(6*(size.x+8),3*(size.y+8),false,Image.FORMAT_RGBA8)
        assert(im.get_size()==size)
        var at=Vector2i((i%6)*(size.x+8)+4,(i/6)*(size.y+8)+4)
        sheet.blit_rect(im,Rect2i(Vector2i.ZERO,size),at)
        cell(9,Rect2(at,size),Rect2(-6,-14,12,20))
    sheet.fix_alpha_edges()
    assert(sheet.save_png(dest+"FxWater.png")==OK)
func _initialize():
    dest=OS.get_cmdline_user_args()[0]+"/"
    file=FileAccess.open(dest+"LeafFX.bin",FileAccess.WRITE)
    file.store_32(0x3146584e)
    atlas()
    stove_atlas()
    water_atlas()
    for key in ["FxEntry0","FxEntry1","FxEntry2","FxEntry3","FxExchange","FxSteam","FxCup","FxStoveB","FxPour","FxWater"]:
        var image=Image.load_from_file(dest+key+".png")
        assert(not image.is_empty())
        file.store_32(image.get_width())
        file.store_32(image.get_height())
    var recorder=Recorder.new()
    for t in 1200:
        recorder.values=[]
        var g=Wash.geometry(0,(t+.5)/60.,1,true)
        Wash.draw_water(recorder,{"water":true},g)
        Wash.draw_foam(recorder,g)
        assert(recorder.values.size() in [81,144])
        floats([g.outlet.x,g.outlet.y,g.water_contact.x,g.water_contact.y,g.scrub.x,g.scrub.y])
        file.store_32(recorder.values.size()/9)
        floats(recorder.values)
    recorder.free()
    print("FX_EXPORT_OK ",file.get_position())
    file.close()
    quit()
