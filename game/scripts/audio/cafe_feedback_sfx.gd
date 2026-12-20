extends RefCounted

# Reuse successful-transaction hooks, the existing SFX bus and preferences.
const DAYBOOK = {
	"bell": preload("res://assets/audio/sfx/daybook_bell.wav"),
	"coin": preload("res://assets/audio/sfx/daybook_purse.wav"),
	"page": preload("res://assets/audio/sfx/daybook_page.wav"),
	"ink": preload("res://assets/audio/sfx/daybook_ink.wav"),
	"flourish": preload("res://assets/audio/sfx/daybook_flourish.wav"),
	"lower": preload("res://assets/audio/sfx/daybook_lower.wav"),
	"upper": preload("res://assets/audio/sfx/daybook_upper.wav"),
}
const PLACE = preload("res://assets/audio/sfx/placement_volume_v02.wav")
const COIN_DROP = preload("res://assets/audio/sfx/SfxCoinDrop.mp3")
const COIN_PICKUP = preload("res://assets/audio/sfx/SfxCoinPickUp.mp3")

static func install(settings):
	settings.effects.merge(DAYBOOK, true)
	settings.effects["place"] = PLACE
	settings.effects["coin_drop"] = COIN_DROP
	settings.effects["coin_pickup"] = COIN_PICKUP
