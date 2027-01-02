extends SceneTree
## Uses the same patch reader as the world streamer.
const FILE = "town/leaf/fixtures00.bin"
const EXPECTED = {
 "10535530": [
  19384,
  11070,
  "e3b50504f4c7f8bdc9f163917148fd2284571b674e3843bc487834ea202dd43f"
 ],
 "10903889": [
  6987,
  6226,
  "025a0b795c8daa067fd25c1556f74ae3b777353554bcbbe4c354421d584b961c"
 ],
 "12109950": [
  3876,
  2456,
  "e6166e0e4a6915d01307ad1d3a7a16e3f0d7dc26c854d6e3d0ddc033ff9c0b6e"
 ],
 "12416434": [
  9688,
  9110,
  "4d7659338c7c2e819890a9f2e453a8f18b3ce1f86c8b0aa34fb334e5e60c57d4"
 ],
 "17103567": [
  16,
  16,
  "be84950eca54408ca3c5d3b51ffd2224301de773ea0bede70ce5bbdb302e24b9"
 ],
 "18035869": [
  189,
  0,
  "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
 ]
}

func _initialize():
	var reader = preload("res://terrain/places/entries.gd").new()
	reader.load_bank("res://terrain/places/station_outside.bin")
	var source = FileAccess.open("res://" + FILE, FileAccess.READ)
	var passed = 0
	for key in EXPECTED:
		var offset = int(key)
		var row = EXPECTED[key]
		var raw = []
		source.seek(offset)
		for channel in 3:
			var size = source.get_32()
			raw.append(source.get_buffer(source.get_32()).decompress(size, FileAccess.COMPRESSION_DEFLATE))
		var result = reader.patch(FILE, offset, raw, {}, 0)
		var digest = HashingContext.new()
		digest.start(HashingContext.HASH_SHA256)
		for stream in result:
			if stream.size() > 0:
				digest.update(stream)
		var correct = digest.finish().hex_encode() == row[2] and row[0]*36 == raw[0].size() and row[1]*36 == result[0].size()
		if correct:
			passed += 1
		print(offset, " ", row[0], " -> ", result[0].size()/36, " match ", correct)
	print("Station prop batches matched ", passed, "/", EXPECTED.size())
	quit(int(passed != EXPECTED.size()))
