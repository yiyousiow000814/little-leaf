"""Revisit the actual crown pages, including both simplified card tiers."""
import io
import struct

from bough_crown import read, Canopy, BASE, np, zstd, leaf_cut, raw


def check(folder=BASE):
    with (BASE/'crown0.bin').open('rb') as fp:
        canopy = Canopy(read(fp))
    packed = [(folder/('crown_'+key+'.bin')).read_bytes() for key in ['cards', 'near']]
    n = struct.unpack_from('<I', packed[0])[0]
    header = np.frombuffer(packed[0], '<u4', 6*n, 4).reshape(n,6)
    packed[0] = memoryview(packed[0])[4+24*n:]
    with (BASE/'lod.bin').open('rb') as lod:
        count, = struct.unpack('<I',lod.read(4))
        rows = np.frombuffer(lod.read(76*count), '<u4').reshape(count,19)
        base = lod.tell()
        offsets = {int(r[i])+base:r[i+1] for r in rows if r[0] for i in (7,11,15) if r[i+1]}
        assert set(offsets)==set(header[:,0])
        quads=0
        for position, bank, offset, size, length_raw, triangles in header:
            lod.seek(position)
            v,n,c,f = read(io.BytesIO(zstd.decompress(lod.read(offsets[position]))))
            data = zstd.decompress(packed[bank][offset:offset+size])
            assert len(data)==length_raw
            stream = io.BytesIO(data)
            color = np.frombuffer(raw(stream), '<f4').reshape(-1,4)
            subset = np.frombuffer(raw(stream), '<i4').reshape(-1,3)
            assert np.array_equal(subset if len(subset) else f, f[~leaf_cut(v,f)])
            assert color.shape == c.shape and np.isfinite(color).all()
            total = len(subset) if len(subset) else len(f)
            for layer in (1,2):
                p, normal, col, idx = read(stream)
                assert np.isfinite(p).all() and np.isfinite(normal).all() and np.isfinite(col).all()
                assert len(p)==len(normal)==len(col)==2*len(idx)
                assert not len(idx) or (idx.max()==len(p)-1 and idx.min()==0)
                assert canopy.safe(p.reshape(-1,4,3)).all()
                total += len(idx)
                quads += len(p)//4
            assert stream.read()==b'' and total==triangles
        print('PASS',len(header),'blocks',quads,'cards')


if __name__ == '__main__':
    check()
