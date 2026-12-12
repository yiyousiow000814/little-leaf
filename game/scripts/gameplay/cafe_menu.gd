extends RefCounted
## One compatible meal and beverage per visit. Absent slots use the original
## service steps. Snapshot at admission so menu edits never retime a live job.
var _recipes:Dictionary={}

static func valid(recipes)->bool:
	if not recipes is Dictionary:return false
	for slot in recipes:
		if slot not in ["meal","drink"]:return false
		var recipe=recipes[slot]
		if not recipe is Dictionary or recipe.size()!=2:return false
		var id=recipe.get("id")
		if not id is String or id.length()>80 or not id.is_valid_identifier():return false
		var seconds=recipe.get("prep_seconds")
		# Match the service codec's finite job clock. Prices, cooking and
		# consumption times remain owned by the approved gameplay rules.
		if not (seconds is float or seconds is int) or not is_finite(seconds) or seconds<=0 or seconds>3600:return false
	return true

func configure(recipes:Dictionary)->bool:
	if not valid(recipes):return false
	_recipes=recipes.duplicate(true)
	return true

func bind_order(record:Dictionary)->void:
	if not _recipes.is_empty():record.recipes=_recipes.duplicate(true)

static func prep_seconds(record:Dictionary,action:String,fallback:float)->float:
	if not record.has("recipes"):return fallback
	var slot="meal" if action=="preparing_food" else "drink"
	return float(record.recipes[slot].prep_seconds) if record.recipes.has(slot) else fallback
