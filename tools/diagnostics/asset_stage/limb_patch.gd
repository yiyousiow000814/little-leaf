extends NinePatchRect
## Godot stretches only the straight middle of a baked stroke. Both end
## radii, width and AA coverage stay in artwork units during articulation.
var density=2.0
const SPAN=10.0

func pose(atlas:AtlasTexture,pivot:Vector2,start:Vector2,axis:Vector2,tint:Color,scale_factor:float):
 density=scale_factor
 if texture!=atlas.atlas or region_rect!=atlas.region:
  texture=atlas.atlas
  region_rect=atlas.region
  patch_margin_left=roundi(pivot.x)
  patch_margin_right=roundi(region_rect.size.x-pivot.x-SPAN*density)
  scale=Vector2.ONE/density
 var length=axis.length()*density
 var extent=Vector2(length+patch_margin_left+patch_margin_right,region_rect.size.y)
 var angle=axis.angle()
 var origin=start-(pivot/density).rotated(angle)
 if size!=extent:size=extent
 if position!=origin:position=origin
 if rotation!=angle:rotation=angle
 if self_modulate!=tint:self_modulate=tint
 show()

func source_pixel(local:Vector2)->Vector2:
 var center=size.x-patch_margin_left-patch_margin_right
 if local.x>=size.x-patch_margin_right:
  local.x+=region_rect.size.x-size.x
 elif local.x>patch_margin_left and center>0:
  local.x=patch_margin_left+(local.x-patch_margin_left)*SPAN*density/center
 return local
