extends RefCounted

# The ordinary contract checks the real card and world input paths. The
# extensions share existing artwork and never enter the shipped catalog.
static func install(model,markup:int=0)->Array:
 var variants=[]
 for source in model.catalog.duplicate():
  if source.kind not in ["plant","lamp","bookshelf","divider"]:continue
  var finishes=["ash","walnut"]
  if source.kind in ["plant","lamp"]:finishes.append("oak")
  for finish in finishes:
   var entry=source.duplicate(true)
   entry.kind="fixture_"+source.kind+"_"+finish
   entry.name=finish.capitalize()+" "+source.kind.capitalize()
   entry.price=41+variants.size()+markup
   entry.decor_art=source.kind
   model.catalog.append(entry)
   variants.append(entry)
 return variants

static func verify(suite):
 var game=suite.game
 var model=game.model
 suite.fixture([])
 game._set_catalog_mode("Shop")
 game._set_catalog_category("Decor")
 game._update_ui()
 var first=model._next_item_id
 for spec in game.variants:
  var card=game.catalog_cards[spec.kind]
  var icon=card.get_child(0).get_child(0).get_child(0)
  var source=game.catalog_cards[spec.decor_art].get_child(0).get_child(0).get_child(0)
  suite.check(card.visible and card.accessibility_name==spec.name and icon.icon_kind==spec.decor_art,spec.kind+" Shop appearance and identity")
  suite.check(icon.has_meta("thumbnail_visual_bounds") and icon.get_meta("thumbnail_visual_bounds")==source.get_meta("thumbnail_visual_bounds"),spec.kind+" thumbnail fit")
  card.pressed.emit()
  suite.check(game.selected_kind==spec.kind,spec.kind+" exact Shop choice")
  game._cancel_selection()
  var id=model._next_item_id
  suite.check(model.place(spec.kind,4,4),spec.kind+" purchased")
  for turn in 4:
   suite.check(model.move(id,4,4,turn),spec.kind+" rotate "+str(turn))
   var point=game.illustration.iso(4.5,4.5)
   suite.check(game.interaction.pick_furniture(point)==id and game.illustration.hit_item(point-Vector2(0,52)*game.illustration.ui_scale*game.illustration.zoom)==id,spec.kind+" floor and raised hit "+str(turn))
  suite.check(model.store_item(id),spec.kind+" owned stock")
 game._set_catalog_mode("Storage")
 game._update_ui()
 for index in game.variants.size():
  var spec=game.variants[index]
  var card=game.catalog_cards[spec.kind]
  var icon=card.get_child(0).get_child(0).get_child(0)
  suite.check(card.visible and card.accessibility_name==spec.name and icon.icon_kind==spec.decor_art and game.catalog_stock[spec.kind]==1,spec.kind+" Storage appearance and unique quantity")
  card.pressed.emit()
  suite.check(game.selected_kind==spec.kind and game.selected_stored_id==first+index and game.rotation_step==3,spec.kind+" exact owned ID and angle")
  game._cancel_selection()
 var cosmetic=game.variants[0]
 for unsupported in ["stove","beverage","rug","table",game.variants[1].kind,42]:
  cosmetic.decor_art=unsupported
  suite.check(model.furniture_art_kind(cosmetic.kind)==cosmetic.kind and model.service_kind(cosmetic.kind)==cosmetic.kind,"decor cannot impersonate "+str(unsupported))
 cosmetic.decor_art="plant"
 cosmetic.workstation="stove"
 suite.check(model.furniture_art_kind(cosmetic.kind)=="stove" and model.service_kind(cosmetic.kind)=="stove","station contact and thumbnail take precedence")
 cosmetic.erase("workstation")
