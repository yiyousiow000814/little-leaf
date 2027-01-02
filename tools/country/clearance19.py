"""Clean intersecting exteriors without moving interiors or changing collision masks.

#740 fcb84282, town plans in metres [u, v (inward), elevation above floor].
Run after the regular door cuts, before the full walkthrough.
"""
import numpy as np
from crane_flights import trim
from flight_clearance import GAME, PLACES, dw, meshes, append, encode, decode, corrected


def plans_for(region):
    with (GAME/"town/interior_data"/(region+".bin")).open("rb") as f:
        return {int(r[0]): r for r in dw.header(f)}


def school(patches, plans):
    # This yard fence passes through both circular classrooms. Clip at the
    # centre of the outer walls so neither post nor rail ends stick out.
    addr = ("town/cloud/yards00.bin", 2947829)
    with (GAME/addr[0]).open("rb") as f:
        f.seek(addr[1])
        data = np.concatenate([np.frombuffer(dw.packet(f), "<f4").reshape(-1,3,m)
                               for m in (3,3,4)],axis=2)
        assert not dw.packet(f)
    for bank in ["yard_fix", "passage"]:
        ops = decode(PLACES/(bank+".bin"), True)[1]
        if addr in ops:
            data = corrected(data, ops[addr])
    mask = np.zeros(len(data),bool)
    pieces = []
    for k in [2221,2222]:
        # The rail is straight across each room, not tangent. Keep its
        # exterior stretch between classrooms intact. Side returns hide
        # both cuts inside the ring, between r=4.10 and r=4.50.
        span = 3.10 if k == 2221 else 3.74
        cut, extra = trim(data, plans[k], [((-span,1.36,-.55),(span,2.65,1.4))])
        assert cut.any() and not (mask & cut).any()
        mask |= cut
        pieces.extend(extra)
    append(patches,addr,data,mask,pieces)


def bake():
    patches = {}
    cloud = plans_for("cloud")
    school(patches,cloud)
    # The rear washroom is a union with the tea shop. Only its exterior
    # silhouette extends into the main room. The divider is at v=5.40.
    for k, mat, addr, data in meshes("cloud", [4829], ["Walls"]):
        cut = [((.16,.38,-.01),(1.05,5.39,2.79))]
        # Keep the ten host faces (door reveal and inner wall to v=.40)
        # intact. Only the annex returns should terminate within the wall.
        _,x,y,z,a,b = cloud[k][:6]
        depth = (data[:,:,:3]-[x,y,z]) @ [b,0,-a]
        annex = depth.max(1) > .405
        mask = np.zeros(len(data),bool)
        mask[annex],extra = trim(data[annex],cloud[k],cut)
        assert mask.sum() == 41
        append(patches,addr,data,mask,extra)
    # Bring the neighbour's roof edge back to the party wall. Move its
    # closed edge and the weights as a unit along the existing pitch.
    # The eave spans u=-7.97..-2.47, from 8.45 m down to 5.8075 m.
    home = plans_for("onsen")[17361]
    x,y,z,a,b = home[1:6]
    axis = np.array([a,0,b])
    for k, mat, addr, data in meshes("onsen",[17363],["Timber","Stone"]):
        u = (data[:,:,:3] - [x,y,z]) @ axis
        edge = (u > -3.40) & (data[:,:,1] > y+5.40)
        mask = edge.any(1)
        assert mask.sum() == (70 if mat == "Timber" else 240)
        assert not ((u[mask][~edge[mask]] > -7.96)).any()
        changed = set(map(tuple,data[edge,:3]))
        static = set(map(tuple,data[~mask].reshape(-1,10)[:,:3]))
        assert changed.isdisjoint(static)
        replacement = data[mask].copy()
        offset = np.array([0.,2.6425/5.50,0.]) - axis
        replacement[:,:,:3] += 1.08 * edge[mask,:,None] * offset
        append(patches,addr,data,mask,list(replacement))
    assert len(patches) == 4
    out = PLACES/"clearance19.bin"
    temp = out.with_suffix(".part")
    temp.write_bytes(encode([],patches))
    temp.replace(out)


if __name__ == "__main__":
    bake()
