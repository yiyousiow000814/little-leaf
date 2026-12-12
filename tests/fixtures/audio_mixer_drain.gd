extends RefCounted
## Test-only: wait for observed mixer progress after ordinary stop/free.
static func wait_for_mixer_cycles(tree: SceneTree) -> Dictionary:
	var started = Time.get_ticks_usec()
	var cutoff = started + 1000000
	var previous = AudioServer.get_time_since_last_mix()
	var previous_end = Time.get_ticks_usec()
	var observed = 0
	var delayed_polls = 0
	var longest_gap = 0
	var invalid = not is_finite(previous) or previous < 0.0
	while observed < 2 and not invalid and Time.get_ticks_usec() < cutoff:
		await tree.process_frame
		var gap = Time.get_ticks_usec() - previous_end
		var current = AudioServer.get_time_since_last_mix()
		previous_end = Time.get_ticks_usec()
		longest_gap = maxi(longest_gap, gap)
		invalid = not is_finite(current) or current < 0.0
		if not invalid:
			if current < previous:
				observed += 1
			elif current > previous and current * 1000000.0 < gap:
				# A slow frame can span whole blocks without a phase decrease.
				# The last mix is younger than the gap between the two reads,
				# so it occurred strictly after the previous observation.
				# Count only one, never infer cycles from elapsed time alone.
				observed += 1
				delayed_polls += 1
		previous = current
	# AudioServer's main-thread update reclaims mixer-retired playback refs.
	if observed == 2 and not invalid and Time.get_ticks_usec() < cutoff:
		await tree.process_frame
	var elapsed = Time.get_ticks_usec() - started
	return {"ok": observed == 2 and not invalid and elapsed <= 1000000,
		"observed_cycles": observed, "elapsed_usec": elapsed,
		"delayed_poll_cycles": delayed_polls, "longest_poll_gap_usec": longest_gap,
		"timeout_usec": 1000000, "invalid_telemetry": invalid,
		"mix_rate": AudioServer.get_mix_rate()}
