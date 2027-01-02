extends RefCounted
## These moored boats overlap their neighbours or the quays with blades extended.
## Fold the two hinged oars aft against the gunwales, on both visible LODs.
const PAIRS = [14,17,18,83,114,118,205,206,207,208,246,251,252,253,254,255,267,284,285,288,387]

static func stow(boat: Node3D, id: int):
	if not id in PAIRS:return
	for part in boat.find_children("桨_*","MeshInstance3D",true,false):
		var side := signf(part.position.z)
		part.basis = Basis(Vector3.UP,-side*1.49)*Basis(Vector3.RIGHT,-side*.295)
