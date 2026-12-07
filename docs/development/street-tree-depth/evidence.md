# Tree ground-anchor ordering

Street trees are now assigned a stable ID, ground point and draw group in the scenery definition. The renderer no longer recognizes the street oak by a coordinate, scale and variant combination. The six current placements and draw groups are unchanged.

The street group is sorted by world depth and stable tree ID, then merged into the existing actors and cars once. A tree is drawn before a street actor at an exact depth tie. Local trees stay in the existing cafe depth pass. With T authored trees, S visible street trees and A sorted actors/cars, the added sort/merge is O(S log S) and Θ(A + S), after a Θ(T) partition. No actor-by-tree scan was added.

- [Native visual checks](https://github.com/yiyousiow000814/little-leaf/actions/runs/47775066310): 8/8 controlled overlap checks, with the same oak at two world placements, both depth sides and both headings. Four ordinary scene images matched the unmodified implementation pixel-for-pixel.
- [Native atlas checks](https://github.com/yiyousiow000814/little-leaf/actions/runs/47775066310): regenerated and retained pixel buffers matched exactly for all three atlases. The original PNGs/imports are unchanged; only the two qualified source fingerprints and an appended provenance record changed; the previous history is byte-for-byte recoverable.
- The existing parking render fixture covers mixed car/actor order, deterministic depth ties, hidden actors in Decorate, no duplicate tree draws, and actor-only operation.

No movement, parking logic, save format or texture changes. No FPS claim.
