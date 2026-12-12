# Offline product classification and pricing

ECO01, ECO02 and ECO10 extend [the economy review](economy-qualification.md).
Run from the repository root after importing the project. Reuse the three one-hour
starter receipts from the existing probe. The output is a review report only.

```sh
python -m tools.qualification.product_pricing "$GODOT_BIN" ../hours
python -m unittest tests.tooling.test_economy tests.tooling.test_product_pricing
python tests/run_integration_candidate.py --only test_economy_revision --output ../product-qa
```

## One definition and its evidence

The diagnostic reads CafeModel.catalog, installed service and decor aliases,
footprints, dining placement parts and floor costs. Use the catalog price even
when the first bin is included. Hidden identities still participate in duplicate
detection. Register is included. No gameplay code imports the evaluator.

Before the native economy suite, the integration runner loads the staged
project with the pinned engine and writes `product-pricing.json` only after
every visible paid item passes. It uses the retained 600-coin opening limit.
The standalone command also rechecks the original starter traces. No network
request, service simulation or benchmark runs in this content gate. #539's
closed historical policy fixtures still require separate review before any
new catalog becomes eligible for activation.

For a compatible Foundation workstation, place this example definition in
the installed catalog through the Foundation extension path. It is a test
example only. Foundation must resolve the workstation role to stove.

```json
{
  "kind": "qa_station", "name": "QA", "price": 150, "workstation": "stove",
  "pricing": {
    "tier": "T1", "level": 1, "material": "unspecified",
    "quality": "baseline", "reference": "stove"
  }
}
```

This definition alone selects the commercial unit basket and the existing
150-coin anchor. Changing T1 to T9 fails the native gate before policy tests.
Level is null or a positive progression requirement. Optional `special` never
adds a premium. Use `Review(rows, budget).run()` with an unlisted design
(`live=0`) to obtain a recommendation before setting its catalog price.
The production gate requires a positive matching list price. The original
Basic prices are inactive proposals, intentionally distinct from live prices.

[Family rules](../../tools/qualification/product_rules.json) refer to
installed Basic identities and [reviewed observations](../../tools/qualification/economy_us.csv).
For example a new family keyed by its Basic kind `reading_light` can reuse
the following rule after review. An unaliased decoration can set
`pricing.family` to that key. A family declaration cannot grant a service role.

```json
{
  "category": "decoration", "market": "household", "unit": "unit",
  "method": "comparable", "essential": false, "basic": "reading_light",
  "reference": "lamp", "coins": 100
}
```

This hypothetical anchor is exercised only in tests. Existing anchors read
#539's fixture. A rule can admit additional reviewed CSV keys via
`comparables`, mapping each key to its exact [material, quality] pair.
Production evidence selects a key. Inline USD, URLs, self-attested returns
or claims of attractiveness are rejected. The gate checks the market, unit,
source URL, date, family and grade against repository evidence. Authenticity
of an observation and the suitability of its proxy require human review.
Only explicitly synthetic tests accept inline observations and supplied pairs.

## Decision rules

1. Use the reviewed Basic price B and median M from economy_us.csv.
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
4. A cost recommendation always leaves gameplay value unqualified under
   #541. To investigate an installed service variant separately, add
   `--compare-service KIND` to the standalone command. Two fresh five-hour
   engine runs place Basic then variant in the same slot on clean source.
   The fixture restores equal operating cash after purchase. Check actual
   installed IDs, paid costs, every other item, coordinates, seed, revision,
   catalog, duty and settlement. Reject nonpositive net gains or a premium
   above incremental gross less payroll including debt. The fixed workface
   must support both products. One comparison cannot establish general
   player value. No real higher-tier benefit is qualified.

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
