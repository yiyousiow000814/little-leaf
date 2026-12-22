"""Artificial observations exercise refusal/parity checks only, never provide evidence."""
import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

from verify import ARCHIVE, BASE, BASE_TREE, BOOTS, ENGINE, GROUP, LIFT, MODES, PHASES, PRODUCTION, review

HEAD = "c"*40
TREE = "d"*40


def put(path, record):
    path.write_text(json.dumps(record))


def modify(path, **fields):
    put(path, {**json.loads(path.read_text()), **fields})


def fixture(directory):
    image_base = Image.new("RGBA", (1360,880), (160,180,170,255))
    rows = {f"turn{turn}-{phase}": {"turn":turn,"step":110+phase_idx,"station": 1,
                                   "token": 2,"actor_guest":3,"custody":phase,"art_ready":True}
            for turn in range(4) for phase_idx, phase in enumerate(PHASES)}
    rows[BOOTS[0]] = {"state":"loading","world_seconds":0,"service_remainder":0,"customers":0}
    rows[BOOTS[1]] = {"state":"welcome","world_seconds":0,"service_remainder":0,"customers":0,"ready_atlases":2,"terminal_frames":4}
    rows[BOOTS[2]] = {"state":"cafe","fresh":True,"saved_games":0}
    for mode in MODES:
        arm = directory / mode
        arm.mkdir()
        source = dict(commit=BASE,tree=BASE_TREE,production_blobs={})
        if mode != "stock":
            source = dict(commit=HEAD,tree=TREE,production_blobs=PRODUCTION)
        put(arm/"source.json",dict(source,mode=mode,exit=0,isolated_native_profile=True,review_flag_used=mode=="on",
                                     native_archive_sha256=ARCHIVE,native_executable_sha256=ENGINE,
                                     observer_sha256="e"*64,x11_packages="synthetic packages for tests only"))
        (arm/"native.log").write_text("Godot Engine v4.6.3.stable.official.7d41c59c4 - synthetic test of parser\n"
                                       + (GROUP if mode=="on" else "") + LIFT
                                       + f"LL_PROVIDER_RENDERED {len(rows)}\n")
        put(arm/"frames.json",dict(engine="4.6.3-stable (official)",display="X11",renderer="llvmpipe test",
                                     scope="water",frames=rows,fixture_only=False))
        for i,n in enumerate(rows):
            image = image_base.copy()
            ImageDraw.Draw(image).rectangle((100+i*3,100,600+i*3,500),fill=(25+i,80,110,255))
            image.save(arm/(n+".png"))


class VerifierTests(unittest.TestCase):
    def args(self,mutate=None):
        run = tempfile.TemporaryDirectory()
        self.addCleanup(run.cleanup)
        directory=Path(run.name)
        fixture(directory)
        if mutate:return mutate(directory),directory,HEAD,TREE
        return directory,HEAD,TREE

    def test_complete_artificial_water(self):
        self.assertEqual(set(review(*self.args())["arms"]),set(MODES))

    def check(self, regex, mutate):
        _result,*args=self.args(mutate)
        with self.assertRaisesRegex(ValueError,regex):
            review(*args)

    def test_refuse_headless(self):
        self.check("not genuine X11", lambda d: modify(d/"on/frames.json",display="headless"))
        self.check("headless-only execution",
            lambda d: (d/"on/native.log").write_text((d/"on/native.log").read_text()+"LL_PROVIDER_FIXTURE_ONLY {}\n"))

    def test_stale_or_wrong_tree(self):
        self.check("stale/wrong source", lambda d: modify(d/"on/source.json",tree=BASE_TREE))
        self.check("unreviewed production delta", lambda d: modify(d/"on/source.json",production_blobs={}))

    def test_changed_coverage(self):
        self.check("missing or unexpected", lambda d: (d/"on/turn2-staff.png").unlink())
        def custody(d):
            p=d/"on/frames.json"; x=json.loads(p.read_text())
            x["frames"]["turn3-staff"]["token"]=99
            put(p,x)
        self.check("wrong item or order", custody)

    def test_water_flag_and_readiness(self):
        self.check("opt-in not actually exercised",
                   lambda d: (d/"on/native.log").write_text((d/"on/native.log").read_text().replace(GROUP,"")))
        self.check("did not have real lead",
                   lambda d: (d/"on/native.log").write_text((d/"on/native.log").read_text().replace(GROUP+LIFT,LIFT+GROUP)))
        def readiness(d):
            p=d/"on/frames.json"; x=json.loads(p.read_text())
            x["frames"]["boot-welcome"]["terminal_frames"]=3
            put(p,x)
        self.check("bypassed original readiness", readiness)

    def test_output_parity_and_nonplaceholder(self):
        def pixel(d):
            p=d/"on/turn2-station.png"
            with Image.open(p) as source:image=source.copy()
            image.putpixel((11,11),(25,80,110,255))
            image.save(p)
        self.check("unequal independently decoded RGBA", pixel)
        self.check("blank native framebuffer",
                   lambda d: Image.new("RGBA",(1360,880),(0,0,0,255)).save(d/"on/turn1-station.png"))


if __name__ == "__main__":
    unittest.main()
