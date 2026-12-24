# Geometry QA

[Master geometry and offline export](../art-audio/master-geometry.md) define the dimensional reference and calibration procedure.

**Milestone status: incomplete.** This increment establishes an offline
registry, measured rule results, geometry predicates, a conjunctive constraint
evaluator and a coordinate capture. Qualification and calibration remain open.
The evidence pin for the initial source audit is
[b59f174](https://github.com/yiyousiow000814/little-leaf/tree/b59f17463f25b40f72ff5a2dac5d2195589a220c).
[Depth and occlusion](depth-occlusion.md) documents renderer behavior, and the
[Art Bible](../art-audio/ART_BIBLE.md) retains aesthetic direction.

## Live 3D coverage

Run each mode in a separate output directory with Godot 4.6.3 on PATH.
For the two rendered checks use a display and the compatibility renderer.

```sh
python -m tools.geometry_qa.native --godot "$(command -v godot)" --out /tmp/ll-geometry --mutations --headless-probes
python -m tools.geometry_qa.native --godot "$(command -v godot)" --out /tmp/ll-cast --live-cast
python -m tools.geometry_qa.native --godot "$(command -v godot)" --out /tmp/ll-shared --shared-cast
```

The cast run samples all eight headings for fox, rabbit and bear. The shared
work run measures each worker's contribution to the same rendered scene and
checks broom contact through the sweep. These checks exercise the current
3D actors. Historical 2D painter calibration does not establish 3D coverage.
Other action poses, hand and prop occlusion and visual approval remain open.

## Run and interpret

From the repository root with Python 3.11 or newer:

```sh
python3 -m unittest discover -s tests/geometry_qa -v
python3 -m tools.geometry_qa --output /tmp/little-leaf-geometry.json
python3 -m tools.geometry_qa.native --godot /path/to/godot --out /tmp/little-leaf-geometry
python3 -m tools.geometry_qa --coordinate-capture /tmp/little-leaf-geometry/coordinates.json \
  --output /tmp/little-leaf-geometry/runtime-report.json
```

The source report resolves a clean production tree against its Git revision.
It includes detected catalog identities and unresolved candidates from tracked
procedural renderer/world scripts and spatial art resources. A registered
identity records provenance and geometry fields. A null field indicates missing
geometry. Candidate generators and resources stay in the denominator while
asset and part discovery continues. Roles, species and variants are currently
discovered independently. Their combinations, interactions, and supported
transforms still need a production enumerator. Asset files, generators and
catalog entries use distinct IDs because their source paths can overlap.

The report denominator is every discovered identity or unresolved candidate
times the 40 rules. Applicability remains UNKNOWN pending a reviewed scope.
Declaration checks and scoped engine observations can report their own PASS,
FAIL or UNKNOWN. A probe failure affects its asset/rule row. A passing probe
alone leaves the mandatory row unresolved. Each result carries its rule, part,
revision, evidence, measurement and expected value. Snapshot mode checks source
blob identities and retains a partial-source warning. `--require-complete`
also requires complete integrated scenario and production fault coverage.

GitHub runs these checks in a parallel Geometry QA evidence lane. It uses
the existing Godot pin and a disposable project and profile. Existing Web,
atlas, browser and release jobs retain their entry points and gates.
The runner and tools live outside `game/`. The capture fixtures are staged
only for tests. Engine timing and package inspection are acceptance evidence
still to collect.

## Qualification increments

- [Foundation PR #525](https://github.com/yiyousiow000814/little-leaf/pull/525)
  established the exact-source registry and offline kernels, 59 coordinate
  comparisons, and native oak rendering controls with four replicated
  fault injections.
- The expanded inspection records furniture atlas part crops and baked turns,
  model composition and route cases, projected drink geometry, camera and
  picking transitions, character anchor and self-occlusion cases. Individual
  probe evidence remains scoped to the observed part, pose, rotation and path.
- Generator registration checks an entry point and its reviewed responsibility.
  Resource discovery follows the shelter textures and samplers and checks
  the coin mesh surfaces and embedded image against its extracted PNG.
  Only those six static resources exclude GEO21–25. Their owners, contacts,
  occlusion and raster equivalence still require separate evidence.
- A mandatory row requires all case IDs and their independently reviewed
  acceptance references. Scoped probes and unsupported applicability claims
  leave that row unresolved. An observed failure stays visible even if
  applicability had previously been exempted.

For #522 run the native command above with `--turnout` and a fresh output
directory. Compare the unchanged scene with a disposable asphalt underpaint at
default and three steps out. Only columns with matching pavement-free asphalt
on both sides supply pale-line evidence. This diagnostic neither changes the
game nor qualifies the curb, traffic or the full raster outside these samples.

### Logical footprints and intersections

For GEO20 on the starter warm oak grid, require a live surface identity
and six point routes. Independently enumerate legal shortest cardinal paths
on the 12 × 9 floor from (2, 2), excluding the plant at (3, 2) while allowing
the rug at (6, 2). Reject exterior and occupied targets. A full partition
between columns 3 and 4 blocks access to (7, 2) until row 3 opens. Bypassing
wall checks must reproduce the unrestricted detour in both partition cases
and leave every other spatial observation intact. This scope excludes actor
clearance, alternate floor finishes, staff scheduling and rendered movement.

The ten single-tile purchases in [the spatial reference](../../tools/geometry_qa/spatial_runtime.py)
use one cell at (4, 4) in every turn. Check the preview, installed item,
lookup and free neighbors on a 3 × 3 grid, plus admission on row 8 and
rejection on row 9. A shifted preview must move only those 40 anchors.
GEO18 checks staff and guest disks against nine solids at the center,
four edges and two corners. The enlarged disk must reject three previously
clear points per actor and turn. The walkable rug remains clear at all seven points.
Removing its placement exception must produce exactly the solid pattern
for both actors in all four turns and reject the center overlap control.
Hidden parts, included equipment and future definitions require separate review.

The 18 static furniture atlas crops are image regions copied by
`blit_rect`. Only these regions lack a body or articulated skeleton
(GEO21–25). A producer change suspends the exemption pending review.
Parent objects, painters, attachments and contact checks remain separate.

GEO16 places a table at (4, 4) and its seat one tile south, west, north
or east in successive turns. Both members must keep the requested turn.
Require the preview and owned-cell decision for all five sets, then actual
placement and installed cells for all four purchasable sets. The legacy
bench instead requires the [owned pair](../design/owned-storage.md#reuse-and-interaction)
assembly replay, including relocation via either member after migration.
At the south edge of the [starter grid](../design/starter-wall-grid-segments.md),
the shared placement path must reject a seat outside ownership and accept
the inward turn. Advancing only the seat offset by a quarter turn must
change all 20 previews, 16 installations and exactly the unowned and
occupied seat decisions. An arbitrary wrong footprint cannot satisfy this test.

GEO18 also checks logical placement overlap for `table_set` only. With
plant 701 at (4, 5), the table at (4, 4) must reject the south seat
(4, 5) and allow the north seat (4, 3). The same quarter-turn fault
must change only the occupied decision of this pair. This does not
qualify seated bodies or visual clearance.

GEO18 tests a [0.30-tile body radius](stove-work-reservation.md) against
the plant's unit cell. The center is 0.29 or 0.31 tiles from its east side,
or 0.22 tiles beyond each edge of its southeast corner. Inflating the
radius to 0.36 must reject both previously clear positions. For the west
starter wall, intersect each path with the two finite solid spans on x = 0,
z = 0–5 and 6–9. Ignoring collision must alter both solid crossings and
the diagonal through the jamb, while the central doorway and path beyond
the wall remain clear. Require all unaffected controls in each replay.
These checks cover logical placement and line segments only.

### Station containment

GEO19 at the beverage station requires one vessel from placement to pickup
and none for a stale claim. All vertices and the entire liquid surface ellipse
must stay inside every inward half-plane of the projected cup before corner
trim. The visible pour must cross the rim ellipse with clearance for the
stroke. Check all four turns from dry through shallow, quarter, half,
three-quarter, filled and ready. At each turn require a positive liquid
depth smaller than the full surface radius minus the base inset. Otherwise
the first-pour case stays unknown even when the sampled phases pass.
Require both an oversized liquid and a
misdirected pour to fail. This covers the station glass, not the sink,
moving hand or final raster.

### Packed furniture regions

For registered bitmap parts, every declared baked turn must occupy an integral,
in-page rectangle at four pixels per original art unit on the manifest-bound PNG.
GEO05 checks the production draw origin against the declared crop offset at
both zero and a signed fractional translation. GEO06 checks destination size
against the original art dimensions. All four requested orientations must
dispatch the correct source region without transposing, including shared images.
Separate one-pixel horizontal offset and height mutations must fail exactly
their own rule on every baked region. These checks cover local blit geometry
before scene transforms. They do not certify the design of the authored pivot.
GEO18 requires disjoint half-open pixel rectangles against **all** other turns and
parts. Shared edges are legal. GEO14 requires at least one transparent pixel on
all four sides of the occupied alpha bounds. The front normal (0,1) rotated
by quarter turns has negative dot product with (1,1) on turns 1 and 2.
Only the stove controls, drawn exclusively on the front, must be empty there.
All other images must be nonempty. New parts inherit these checks, never a
blank-image exception.

Use `--furniture-regions` with the native headless mutation receipt. Aliasing
two equal-size counter turns must yield an intersection. Trimming the left
guard exactly to ink must violate clearance without changing occupied size.
These are bitmap storage rules. They cannot establish world clearance, painter
completeness outside the crop or correctness of a whole furniture assembly.

## Calibration and scope

The native calibration job attaches a single visual review with original
same-scale frames, measurements, constraint results and source receipts.
A captured pose is a measurement. The measured proportions become acceptance
criteria only through explicitly reviewed approval. Existing functional
conditions continue to run while the visual choices are pending.

- **Mathematical invariants** cover operations such as affine inversion,
  injective ground projection, polygon validity and intersections. Derive
  camera-space expectations from the declared basis and explicit elevation.
- **Documented product geometry** can define an oracle for its own scope.
  Record the exact approved reference. Source observations alone cannot
  establish that visual proportions were approved.
- **Functional constraints** describe support, overlap policy, reachability,
  clearance and contact. Test them jointly in the same pose and context.
- **Open calibration** includes species-neutral proportions and articulation
  envelopes, physical reference dimensions across furniture, vehicles and
  buildings, and part-specific contours and transparent ownership policy.
  Record each with its approving reference before treating it as authoritative.

The ground tile is 78 × 39 presentation px at unit scale, with a (39, 19.5)
basis. Furniture local horizontal units use a (34, 17) basis and convert to
world tile units by 34/39. Authored heights remain presentation px with
separate kitchen and checkout mappings. Character poses use local
presentation px. Keep logical world, interpolated visual position, planted
feet in unscaled projection pixels, camera translation and ordering anchors
explicit. The coordinate fixture measures projection APIs and the camera and
stance anchors. Completed raster ownership is a separate observation.

## Milestone ledger

Current owners are Geometry Foundation (01–05), Asset and Assembly
(06–15), Spatial (16–20), Anatomy and Motion (21–30), Visibility and Rendering
(31–40), and Independent Qualification and Integration across all rules.
Qualification below distinguishes evidence already exercised offline from
outstanding production acceptance.

| ID | Requirement | Existing coverage | Implementation | Qualification | Status | Remark |
|---|---|---|---|---|---|---|
| GEO01 | Coordinate System | Ground inverse and camera modes | kernel and API capture | Offline axes and inverses | Open | Capture on exact source |
| GEO02 | Unit & Scale | World and furniture projection constants | Three camera modes, both tile axes and scale factors | Rational fixtures and wall-detail scale mutation | Open | Asset-specific physical references |
| GEO03 | Projection | Isometric axes and elevated projection | projection oracle and capture | Offline diamond and mutation | Open | Production coordinates and approved inclined edges |
| GEO04 | Transformation | Camera and furniture rotations | affine transforms and capture | Offline round trips | Open | Runtime composition, retained pan and view transitions |
| GEO05 | Pivot & Origin | Ground anchors and mirrored characters | anchor comparisons | Offline pivot mutation | Open | Measure per-family pivots and lifecycle |
| GEO06 | Dimensions | Wall heights, footprints and tabletop dimensions | range and bounds predicates | Offline dimensions | Open | Calibrate actual rendered dimensions |
| GEO07 | Internal Proportion | Dining style contours | ratio predicate | Offline ratio boundaries | Open | Approve independent component ratios |
| GEO08 | Topology | Wall segments and dining polygons | polygon validator and tabletop extraction | Source contour mutation | Open | Extract authored and observed production polygons |
| GEO09 | Thickness | Wall physical and visual offsets | wall and basin rim checks | Pinned declarations and mutations | Open | Verify physical/visual registration in completed scenes |
| GEO10 | Symmetry & Alignment | Opening and dining alignment | symmetry and angle predicates | Offline asymmetric controls | Open | Explicit applicable axes by part |
| GEO11 | Relative Scale | Historical scale studies | relative dimension predicate | Offline comparisons | Open | Approve cross-family ratios |
| GEO12 | Attachment | Door/window model attachments | attachment predicate | Offline alignment fixtures | Open | Measure authored and observed attachments |
| GEO13 | Support | Tray and sink anchors | support predicate and tray anchor adapter | Source support mutations | Open | Observe cup/pan footprints and load contact |
| GEO14 | Fit & Clearance | Clearance and workface tests | interval and outlet clearance probes | Source outlet mutations | Open | Full swept clearance through interactions |
| GEO15 | Modular Connection | Five dining products including the owned-only bench | Four turns, migration, reconnect from either member and invalid links | Require both seat-direction and detached-link production faults across all products | Open | Logical pair only. Wall joints and rendered docking remain separate |
| GEO16 | Footprint | Dining pairs and starter grid | Logical cell offsets and ownership | Four turns and injected seat rotation | Open | Other footprints and expanded plots |
| GEO17 | Volume | Starter wall and slot extents | prism predicates | Offline bounds | Open | Calibrate occupied vertical extents |
| GEO18 | Intersection | Starter door and plant placement | Finite segment and disk clearance | Wall bypass and inflated radius | Open | Other volumes and allowed overlaps |
| GEO19 | Containment | Cup and sink contacts | opening and containment predicates | Station glass with two source faults | Open | Sink and carried liquid |
| GEO20 | Accessibility | Guest/staff path rules | independent reachability and apertures | Offline witness paths | Open | Production paths and blocking transitions |
| GEO21 | Skeleton | Character pose traces | skeleton requirements | Offline graph controls | Open | Species rest-pose joint metadata |
| GEO22 | Body Proportion | Historical character studies | approved-band proportion checks | Offline oversized control | Open | Independent neutral calibration by species |
| GEO23 | Joint Limits | Cooking, pickup, washing and dish drop | Signed bends and target-derived angles | Reflections and shortened fallback stroke | Open | Independent anatomical ranges, unsampled phases and roles |
| GEO24 | Limb Consistency | Articulated painter arms | Fixed two-link lengths across four facings | Grip, fallback, pickup and both sink arms | Open | Compare against qualified rest lengths |
| GEO25 | Body Envelope | Rendered silhouettes | body-part envelopes | Offline allowed and invalid pairs | Open | Production part envelopes and adjacency policy |
| GEO26 | Reachability | Order reach and work stance | joint reach feasibility | Offline reach and collision constraints | Open | Observe workfaces with calibrated body |
| GEO27 | Contact Constraints | Tool and service contact tests | Grip, wrist, plate and scrub residuals | Pickup at .65, sampled washing .8–18.7 s and last visible sweep at 60 Hz | Open | Lift, lowering, fallback shaft rigidity and rendered readability (#535, #536) |
| GEO28 | Motion Continuity | Moving character visual clocks | timed continuity predicates | Offline snap and loop boundaries | Open | Production motion traces |
| GEO29 | Swept Volume | Continuous floor approach | swept capsule and disk checks | Offline tunneling mutations | Open | Conservative bounds through curved animation paths |
| GEO30 | Grounding & Balance | Walk gait and foot planting | support and balance predicates | Offline planted-foot controls | Open | Measure grounding transitions |
| GEO31 | Depth Ordering | Painter order and oak captures | reference ray depth | Offline reversal controls | Open | Qualify actual completed pixel ownership |
| GEO32 | Partial Occlusion | Trees, chair backs and props | per-part ray ownership | Offline partial occlusion | Open | Independent part contours and production ownership |
| GEO33 | Self-Occlusion | Arm and tool layer rules | per-part reference and observation | Offline ownership primitives | Open | Scene-specific self-occlusion references |
| GEO34 | Clipping | Viewport and atlas parts | completed pixel registration predicates | Offline clipping controls | Open | Capture actual render and mask edges |
| GEO35 | Visibility Continuity | Retained visibility tests | transition trace comparison | Offline missing frame control | Open | Production transitions through creation and removal |
| GEO36 | Camera Consistency | Camera geometry lifetime | coordinate API and pixel conditions | Offline camera metamorphism | Open | Verify completed world rendering across modes |
| GEO37 | Visual Registration | Atlas manifest and parity receipts | pixel registration comparator | Offline offset detection | Open | Bind reference pixels and imported instances |
| GEO38 | Picking Geometry | Character and furniture picking suites | logical or visible hit checks | Offline region comparison | Open | Live input and intended visible picking |
| GEO39 | Shadow & Light Geometry | Existing art light/shadow treatment | shadow anchor and direction check | Offline vector conditions | Open | Document lighting and exemptions by family |
| GEO40 | Rendering Equivalence | Existing canonical atlas parity | qualified-baseline frame comparison | Offline stale or unqualified rejection | Open | Production equivalence and platform acceptance |
