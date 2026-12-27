"""Use the reviewed #740 survey directly. Neither the coast nor doorway deltas are additive."""
import hashlib, io, json, tarfile
import numpy as np
from PIL import Image

FIELDS = {
    "高度图_16位.png": "6582483eb9b52fbaf49e99d76648eaaa64a653d41f37f6ed4c4358c8ac3be2ba",
    "水面高度图_16位.png": "17075ca68c62fbd88295803f259f175cc2fe91dc2a4b83bcbecbc7f2ffa83392",
}
LAYERS = {name + ".geojson" for name in ("房子","地块","小物件","路面","道路","线状物")}

def load(path):
    def local(feature):
        p = feature['geometry']['coordinates']
        while isinstance(p[0], list):
            p = p[0]
        return 5457 <= p[0] < 6195 and 15711 <= p[1] < 16323
    result = {}
    with tarfile.open(path, 'r|xz') as tf:
        for entry in tf:
            name = entry.name.removeprefix('./')
            if name not in LAYERS | FIELDS.keys() | {'房子高度.json'}:
                continue
            raw = tf.extractfile(entry).read()
            if name in FIELDS:
                expected = {FIELDS[name]}
                # #740 80975d5 updates 37 posts outside the island.
                if name == "高度图_16位.png":
                    expected.add("20ef5b94316fd1fd9725fec0459d20cfa707ee16448dfb7a468c079dfc0edf60")
                if hashlib.sha256(raw).hexdigest() not in expected:
                    raise ValueError("Review new world heights before importing " + name)
                pixels = np.asarray(Image.open(io.BytesIO(raw)))
                assert pixels.dtype == np.uint16 and pixels.shape == (2934,4668)
                result[name] = pixels.astype('<f4') / 50 - 200
            elif name in LAYERS:
                result[name] = {'features': list(filter(local,json.loads(raw)['features']))}
            else:
                result[name] = json.loads(raw)
    assert FIELDS.keys() <= result.keys()
    houses = {f['properties']['id']:f['properties'] for f in result['房子.geojson']['features']}
    assert len(houses)==76 and houses[12166]['door']==[5821.0,15812.5] and houses[2023]['door']==[5801.4,15897.1]
    heights = result['房子高度.json']
    heights['房子'] = [v for v in heights['房子'] if v[0] in houses]
    return result
