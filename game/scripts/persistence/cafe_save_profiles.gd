extends RefCounted
## Resolve only the named native file in the current profile. Older saves
## require an explicit import and never participate in automatic discovery.
const SaveContract=preload("res://scripts/persistence/cafe_save_contract.gd")
const SETTINGS_FILE="user://little_leaf_settings.cfg"

static func progress_path()->String:
 return _existing(SaveContract.PRIMARY_FILE)

static func settings_path()->String:
 return _existing(SETTINGS_FILE)

static func _existing(file:String)->String:
 var path=ProjectSettings.globalize_path(file).simplify_path()
 return path if FileAccess.file_exists(path) else ""
