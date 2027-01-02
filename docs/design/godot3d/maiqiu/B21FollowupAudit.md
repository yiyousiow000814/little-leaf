# B21 crossing and signal follow-up — approved scope only

Design: 2a4e9d7e (15 crossing instructions); latest source verified 78b444d7 including the explicit two lane-side lamp coordinates from 0fe5057a. Game review baseline ffae21be; merged on 5f8da8a3 preserving B20's 21 retired IDs, phase safeguard, and all other existing records. Owner approved this B21 scope on Jan 2, 2027. B19 lamp models remain unchanged.

## Accepted
12 crossings: White Crane 42,45; Xingchuan 4,5; Little Leaf 62,70,71/112,75,76,77,80,82,85. 144 author white stripes and 24 tactile groups; 66 old stripes, 720 tactile small rectangles, three old refuge islands precisely replaced. Existing non-target markings and roads preserved. Both directions 2,704 actual Footpath steps, every route reached endpoint, zero blockage/no ground/DEM fallback, max step 12.7907 cm to 3.0922 cm. Real regional Godot diagnostic camera images, matched before/after; not a full route or packaged player/gameplay/iGPU FPS approval.

Three White Crane main signals #42–44 use original v2 GLB. Prior 3.53–3.66mm measurement was from the cap to tile top rather than actual support; 102/102 vertices have the unchanged wood eave 14.34–14.47mm below. Verified near visual and same original source v2 compressed near/far; 32/34 blocks preserved. Existing 3,601 state observations for 148 signals are inherited, not a new full state sweep.

Crossing-entry posts 505 and 10400 only use latest explicit coordinates. Both actual ground heights match within 0.1mm, foot clearance to lane 0.1572/0.1791m, tactile 0.5557/0.5625m; source models, yaw and relative bulb height retained. #536's complete prior record is unchanged. B36 #86 unchanged. Guarded JSON merge modifies exactly these two tuple rows, no other raw survey data and no B20 skip changes.

## Held unchanged
Three newly instructed crossings overlay six existing drain grates:
- Little Leaf #73/#114: (8502.8,6801.2) 0.130420m² and (8510.6,6795.9) 0.172120m².
- Little Leaf #78/#119: (8492.3,7411.2) 0.201788m² and (8495.6,7400.4) 0.196161m².
- Xingchuan #14: (25298,10343.7) 0.029978m² and (25298.01,10356.21) 0.133799m².
Total 0.864266m². No trimming stripes or editing grate position. Old markings, tactile/ramps and #536 kept; zero changed faces in all held crossing areas. 684 held-route steps verify existing steps 12.5114/12.5534/12.7616cm unchanged. #63 vehicle-only; #64/#66 and opposite #105/#107 await station street, no geometry change. White Crane #43/#44 nearby pre-existing curb triangles appear before and after, not introduced by these 12, retain. B14 table and parking map updates separate, no intersection of authored changes.

## Runtime evidence
93 production packets validated by actual Godot replay, positions/colors SHA 93/93 matched, no discrepancy. A local immutable overlay at existing stream offsets: 160,608 to 192,393 triangles in affected packets (+31,785), 851KiB bank, zero atlas expansion, worker apply total 45.146ms/max packet 5.628ms (not measured frame rate). No added per-frame loop. Original packet sizes/dropped-face hash guarded in production patch; source geometry preserved elsewhere. Five authored v2 signal styles combined bank regenerated exact candidate SHA256 3b0f96f4b101c465f552d5da1095e145fe30e62fe746fe9e98a246238918e9a0. All scope12 diagnostic regional runs ended exit 0, 65 final images, original and held controls.

Images: Crane45 and Leaf112 are matched day/night same camera, Signals/ Lamps show approved scope, HeldGrates depicts the rejected 15-site trial (not the shipped candidate), OldCurbs shows pre-existing curb issue. Pictures are resized evidence only. Full 20-page actual review was delivered to the owner.
