extends RefCounted

# 13343, level 2. The return wall is three vertically stacked pairs of
# prisms. Retain its tapered jamb, leave the full stair width (1.15 m)
# clear up to the lintel at +2.10 m. Both physics and drawing use these rows.
static func fit(rows: PackedFloat32Array):
	for i in range(0, rows.size(), 20):
		if not is_equal_approx(rows[i+3], 3.85) or not is_equal_approx(rows[i+11], -2.85):
			continue
		if not is_equal_approx(rows[i], -.15):
			continue
		var half := rows[i+5]*.5
		if rows[i+7]-half < 3.199 or rows[i+7]+half > 5.301:
			continue
		var upper := is_equal_approx(rows[i+8], 1.15) and is_equal_approx(rows[i+10], -1.35)
		var lower := is_zero_approx(rows[i+8]) and is_equal_approx(rows[i+10], -1.15)
		if not upper and not lower:
			continue
		rows[i+3] = 3.85 if upper else 3.775
		rows[i+11] = -1.70
		rows[i] = -.075
		rows[i+8] = 0.
		rows[i+2] = 0. if upper else -.075
		rows[i+10] = -.20

# Fire station. A 15 cm wall thickness was missing under the door from
# the knot room to the second-floor corridor. Tie the two finished floors
# together here, without shifting either surveyed staircase.
static func sill(rows: PackedFloat32Array, solids: Array):
	for i in range(0, rows.size(), 20):
		if not is_equal_approx(rows[i], 37.1) or not is_equal_approx(rows[i+10], 2.2):
			continue
		if not is_equal_approx(rows[i+7], 3.16) or not is_equal_approx(rows[i+11], -7.5):
			continue
		for gap in [Vector2(-5.55,1.), Vector2(-3.,2.8)]:
			var slab := rows.slice(i, i+20)
			slab[0] = gap.y
			slab[3] = gap.x
			slab[10] = .15
			slab[11] = -8.675
			solids.append([0,rows.size()/20])
			rows.append_array(slab)
		return
