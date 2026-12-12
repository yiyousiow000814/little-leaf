# Offline product classification and pricing

ECO01, ECO02 and ECO10 extend [the economy review](economy-qualification.md).
Run from the repository root after importing the project. Reuse the three one-hour
starter receipts from the existing probe. The output is a review report only.

```sh
python -m tools.qualification.product_pricing "$GODOT_BIN" ../hours
python -m unittest tests.tooling.test_economy tests.tooling.test_product_pricing
python -m tests.tooling.test_product_pricing
```

## One definition and its evidence

The diagnostic reads CafeModel.catalog, installed service and decor aliases,
footprints, dining placement parts and floor costs. Use the catalog price even
when the first bin is included. Hidden identities still participate in duplicate
detection. Register is included. No gameplay code imports the evaluator.

For a compatible Foundation workstation, keep the normal kind, price, footprint
and workstation on the authoritative item. An example of its optional
`pricing` field for a synthetic comparison follows. Supply original observations
and a reviewable citation for real work. No product is installed by this example.

```json
{
  "tier": "T2", "special": false, "level": 2,
  "material": "steel", "quality": "tested finish",
  "source": "synthetic comparison", "specification": ["stove", "steel", "tested finish"],
  "unit": "unit", "usd": ["189.98"], "proposed": 300
}
```

New variants require evidence. Existing Basic definitions inherit T1 and
unspecified material where no structured grade exists. Level is a separate
positive progression requirement or null. Special Edition adds no price.
The exporter resolves family from installed behavior, never from a claimed
upgrade. Category, capability, dimensions in cells, basis, Basic identity,
USD median and unit are returned with the recommendation. For offline designs
use `Review(rows, budget, controls).run()` with the same exported shape
(`kind, role, cells, live, pricing`). Zero live means unlisted for a design.
A listed variant must agree with its proposal. See the [fixtures](../../tests/tooling/test_product_pricing.py).
New families need a reviewed rule and Basic anchor. No family needs a complete ladder.

## Decision rules

1. Use the retained Basic price B from #539 and median M from economy_us.csv.
   Check market and unit. Dining compares like kits, equipment and cleaning
   compare commercial units, decoration compares household units. Flooring
   compares USD per square foot relative to the same Basic cell and scales by
   covered cells. No absolute square footage or service gain is inferred.
2. For matching material and quality observations V, compute B × V / M times
   coverage. Use exact fractions, median for target and rounded observed
   endpoints for bounds. No separate material, size or attractiveness bonus.
   A source string and matching specification are checkable, the underlying
   evidence and desirability still need human review.
3. Intersect with the provisional bands below, a floor of half the historical
   list price rounded down plus one, and half the audited opening budget for
   Basic essentials. Apply #539 retail rounding inside the intersection.
   A proposal must be on the grid. Reject empty ranges and inversions within
   a family. Never round a balance, paid cost, undo or refund.
4. For a functional premium set `functional` true and pass `--controls pairs.json`.
   Map kind to two 300-minute probe receipts with `product` identifying Basic
   then variant. Match seed, revision, layout and capital. Audit settlement and
   cap the premium at positive incremental gross less payroll including debt.
   The producer must establish the isolated product substitution. No current
   upgrade is credited. Decorative and floor claims are ineligible.

| Internal class | Provisional ratio | Synthetic stove at B = 150 | Synthetic floor at B = 5 |
|---|---:|---:|---:|
| T1 Basic | 1 | 150 | 5 |
| T2 Standard | 1.5–2 | 300 | 10 |
| T3 Advanced | 2.5–4 | 450 | 15 |
| T4 Premium | 5–8 | 900 | 30 |
| T5 Luxury | 10–20 | 1,800 | 60 |

The bands screen proposals. They are not estimates of willingness to pay.
The five-coin grid leaves just 10 for a Standard floor. Retro at 1,300/300
falls between Advanced and Premium. Even where Cottage and Refined fit a
band, no measured improvement supports it. Keep those three and both existing
non-Basic floor finishes as named holds with no recommendation. Oak 300 and
beverage 300 together exhaust the 600 safe spend. Sink 250, bin 35 and lamp
200 retain their prior anchors. Higher classes, customer preference and
attractiveness require separate product and gameplay review under #541.

The opt-in benchmark times validation plus report generation and repeats it
under tracemalloc excluding prebuilt inputs. Sorting is O(n log n) worst case,
storage O(n). No frame, save or startup work is added.
