extends RefCounted
## Blender angles run counterclockwise, with zero facing the viewer.
const TURN_COUNT := 180
const COUNT := TURN_COUNT + 4
const CANVAS := Vector2i(276,240)
const SIZE := CANVAS * 4
const TURN_CROP := Rect2i(4,0,268,240)
const COLUMNS := 15
const TURN_SIZE := TURN_CROP.size * Vector2i(COLUMNS,6)
enum Page { ROAD, ARRIVAL, DEPARTURE }

static func page(index:int) -> int:
	if index>=TURN_COUNT:return Page.ROAD
	# Entry spans 225 through zero to 45. Reverse and both exit routes
	# stay between 45 and 225. Only one half-orbit needs to be resident.
	return Page.DEPARTURE if index>=23 and index<113 else Page.ARRIVAL

static func nearest(angle:float) -> int:
	var degrees := fposmod(-rad_to_deg(angle),360.)
	var axis := floori(degrees/90.)
	if absf(degrees-(45.+90.*axis))<=.5:return TURN_COUNT+axis
	return roundi(degrees*.5)%TURN_COUNT

static func region(index:int) -> Rect2i:
	if index>=TURN_COUNT:
		var axis := index-TURN_COUNT
		return Rect2i(Vector2i(axis%2,axis>>1)*CANVAS*2,CANVAS*2)
	var slot := posmod(index-23,90)
	@warning_ignore("integer_division")
	return Rect2i(Vector2i(slot%COLUMNS,slot/COLUMNS)*TURN_CROP.size,TURN_CROP.size)

# Half-orbits share exact cardinal exposures (odd degrees). Never read
# the opposite turn page at 45 or 225 degrees or on a straight road.
static func bracket(angle:float)->Vector3:
	var degrees=fposmod(-rad_to_deg(angle),360.)
	var axis=floori(degrees/90.)
	var straight=45.+90.*axis
	var road=TURN_COUNT+axis
	var difference=degrees-straight
	if absf(difference)<.0001:return Vector3(road,road,0.)
	var frame=floori(degrees*.5)
	if absf(difference)<=1.:
		return Vector3(road,roundi((straight+signf(difference))*.5),absf(difference))
	var weight=degrees*.5-frame
	if weight<.00001:return Vector3(frame,frame,0.)
	return Vector3(frame,(frame+1)%TURN_COUNT,weight)
