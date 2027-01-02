extends RefCounted

# Fit to the surveyed joints before the shared MultiMesh + collider pass.
# Dimensions are local metres. The archived parts are guarded by both their
# material dimensions and centres, so a replaced flight cannot shift a wall.
static func fit(rows: PackedFloat32Array, district: String, id: String):
	if district=="wheat" and id in ["11063","11064"]:
		# The annex floor, ceiling and joist ends were flush with the
		# outside plaster. Keep the connection to the main room intact.
		var side := id=="11063"
		var width := 3.4 if side else 4.3
		var depth := 5.5 if side else 3.28
		var x := 6.0 if side else 1.09
		var z := -5.41 if side else -8.74
		for i in range(0, rows.size(), 20):
			if not is_equal_approx(rows[i],width) or not is_equal_approx(rows[i+3],x):
				continue
			if is_equal_approx(rows[i+10],depth) and is_equal_approx(rows[i+11],z):
				rows[i+10] -= .16 if side else .08
				if not side:rows[i+11] += .04
			elif not (is_equal_approx(rows[i+10],.14) and is_equal_approx(rows[i+7],2.92) and absf(rows[i+11]-z)<depth*.5):
				continue
			rows[i] -= .08 if side else .16
			if side:rows[i+3] -= .04
		return
	if district=="kasa" and id=="269":
		const LOFT := 184*20
		if rows.size()>=LOFT+20 and is_equal_approx(rows[LOFT+3],-5.73) and is_equal_approx(rows[LOFT+11],-8.95) and is_equal_approx(rows[LOFT+8],-1.05):
			# Match the ends of the two flights at v=8.420 and u=-5.200.
			rows[LOFT+2]+=.005
			rows[LOFT+3]+=.0025
			rows[LOFT+8]-=.005
			rows[LOFT+11]+=.0025
		return
	if district=="kasa" and id=="286":
		const TURN := 28*20
		if rows.size()>=TURN+20 and is_equal_approx(rows[TURN+3],.06) and is_equal_approx(rows[TURN+11],-7.50) and is_equal_approx(rows[TURN],1.05):
			# The last straight tread ends at -.470, the next starts
			# at -6.970. Both joins were 5 mm short on this platform.
			rows[TURN]+=.005
			rows[TURN+3]-=.0025
			rows[TURN+10]+=.005
			rows[TURN+11]+=.0025
		return
	if district == "kasa" and id in ["263", "265"]:
		# Round-trip traces hit a 5 mm seam where these turns meet the
		# last riser. Extend only the open end of the actual landing.
		var k := 28*20
		if rows.size()<k+20 or not is_equal_approx(absf(rows[k+8]),1.05):
			return
		if id=="263" and is_equal_approx(rows[k+3],4.56) and is_equal_approx(rows[k+2],-1.05):
			rows[k+2]-=.005
			rows[k+3]-=.0025
		elif id=="265" and is_equal_approx(rows[k+11],-6.91) and is_equal_approx(rows[k+8],-1.05):
			rows[k+8]-=.005
			rows[k+11]+=.0025
		return
	if district == "kasa" and id in ["289", "312"]:
		# A 1.05 m square platform leaves 5 mm open because these stairs
		# were rounded to centimetres. Extend only the edge abutting a run.
		var index := 644 if id == "289" else 642
		var k := 20 * index
		if rows.size() < k + 20 or absf(rows[k+7] - 4.7821) > .0002:
			return
		if not is_equal_approx(rows[k+8],1.05) or not is_equal_approx(rows[k+2],-1.05):
			return
		if id == "289":
			rows[k+8] += .005
			rows[k+11] -= .0025
		else:
			rows[k+2] -= .005
			rows[k+3] += .0025
	elif district == "star" and id == "10572":
		# A 0.08 m wide slot between the two flights opened directly
		# below the bottom riser. Carry the lobby floor under its toe.
		const SILL := 31 * 20
		if rows.size() < SILL + 20 or not is_equal_approx(rows[SILL+10],1.2):
			return
		if is_equal_approx(rows[SILL+11],-4.83) and is_equal_approx(rows[SILL],2.2):
			rows[SILL+10] += .11
			rows[SILL+11] -= .055

	elif district == "star" and id == "7092":
		# The LDK lining crosses the left jamb on this slightly angled
		# frontage. Return it to the 1 m opening centred on x = +.04.
		const LINING := 45 * 20
		if rows.size() < LINING + 20 or not is_equal_approx(rows[LINING],4.5):
			return
		if is_equal_approx(rows[LINING+3],-2.3) and is_equal_approx(rows[LINING+11],-.225):
			rows[LINING] -= .41
			rows[LINING+3] -= .205
