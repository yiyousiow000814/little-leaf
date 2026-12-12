# Offline economy review

[Scope, evidence and open gates](https://github.com/yiyousiow000814/little-leaf/issues/537) ·
[Roadmap](../roadmap.md#original-requirements) · [Policy inputs](../../tools/qualification/economy_policy.json)

Run from the repository root in a disposable imported checkout with the pinned editor.
Use fresh output directories outside Git. The probe disables save writes and SFX, runs
the public starter after opening, and steps live staff and service at 100 ms without drawing.
The tests/tooling suite discovers the fast checks. Ordinary CI excludes sweeps.

```sh
python -m unittest tests.tooling.test_economy
python tools/qualification/economy_probe.py "$GODOT_BIN" ../hours
python tools/qualification/economy_probe.py "$GODOT_BIN" ../long --minutes 300 --layouts starter seat --seeds 0
python tools/qualification/economy_probe.py "$GODOT_BIN" ../candidate --policy tests/fixtures/economy-policy.json
python -m tools.qualification.economy_retail ../hours ../long ../review --candidate ../candidate
python -m tools.qualification.economy_report ../hours ../sensitivity --long-source ../long
```

## Read the evidence

- Samples contain cumulative payments counted, gross coins, wages paid, unpaid wages,
  wallet, guests generated and cleanups. Payment times are deciseconds. Seed zero uses
  the fresh arrival clock. Other seeds shift its phase. Identical counts can recur.
  Busy means assigned to a job, including travel. Generated guests can leave unpaid.
- Measure one change against its parent in `PAIRS`. The five-seat fixture adds three
  seats to the two-chef case. Larger fixtures start with 15,000 to isolate capacity.
  `slow` lengthens eating by half and `sparse` advances the arrival clock at quarter
  speed. A 45-second cooking action bounds one continuously busy chef at 80 meals/h
  before travel, dining and checkout. Empty land contributes no automatic capacity.
- Wealth counts new assets at cost, excludes sunk hiring fees and free endowments,
  and subtracts debt. A negative opening balance means an unfunded comparison.
  Repeating an hour ignores warm service. Strategy switches restart the measured
  hour. Decorative purchases assume neutral placement and equal-seat styles use
  the same service trace. Test specific placements before inferring actual throughput.
- The model receives 200 once on register commit or legacy eating completion. Active
  manual cleanup adds one coin separately. Support credits are exceptional. Neither
  enters these unattended runs. Payroll accrues by duty, bills whole coins per
  minute and carries debt. Extra chefs/waiters/cleaners cost 2800/2200/1800.
  The included cashier draws wages. A closed, drained café stops accruing payroll.
- Shop, walls, openings, floor finishes and parking use their own historical
  receipts. Same-session reversals can return full cost. Ordinary furniture resale
  floors half the paid basis. Replacement quotes net eligible credits. Storage
  retains ownership. Land follows adjacency at 10k/18k/30k. Parking costs 50k.
  Never rebuild historical basis from the current shop.

## Basic affordability review

The [Basic fixture](../../tests/fixtures/economy-basic.json) supersedes the first
proposal for review. Keep the earlier file for regression and receipt history.
Generate prices with `python -m tools.qualification.economy_basic ../hours`.
Opening cash less 500 planning reserve and 100 pre-payment payroll leaves 600.
Split that between seating and one station. Scale the two families separately,
keep historical half-sale values below replacement quotes and retain the prior
decoration basket. The 10-minute payback test is a sensitivity, never a gate.

Run `res://tests/diagnostics/measure_investments.gd` in a disposable staged
project with a saveguard profile and the pinned debug editor. Pass the policy
path, comma-separated purchases, seat price, minutes and purchase buffer after
`--`. For example use `res://tests/fixtures/economy-basic.json plant,table_set,parcel 300 300 600`.
Capture each INVEST JSON line without its prefix into a separate file outside
Git. Verify with `python -m tools.qualification.economy_basic ../hours --paths ../paths`.
This keeps live staff, journeys and checkout running across Apply and hiring.
The optional recipe snapshot check runs when the Foundation menu is present.

## Reproduce the routing and recovery checks

Run `python -m tools.qualification.economy_replay "$GODOT_BIN" ../stage ../decor-run`
on an imported project containing tests. Two fresh profiles run 180,000 ticks
each. Seed 540 is a new diagnostic control. The original concurrent failure
at c14c155 did not capture an RNG state, exact tick or native instruction
addresses. For a short capture test add `--capture-check`. This deliberately
stops before staff tick 601, then verifies a fresh replay against the last
valid state and the completed minute checkpoints. It cannot diagnose the
original incident. Investment probes rotate two checksummed files before
each purchase, service step and staff update. A torn write leaves the prior
boundary readable. The runner retains the command, input hashes, engine log,
minute snapshots and failure.json on a failed run. Compare failures leave
divergence.json. Preserve the whole directory. A boundary is the last
recorded input to a step, not an instruction pointer or native dump.
Use `--watch TICK` with a new output directory for individual queries. On the
combined tree the replay also emits Foundation journey hashes. The controller
intentionally caches by starting cell and topology across subcell centering.
Only misses are recomputed. Even two identical completions cannot close an
unexplained native crash.

Use the debug editor with a disposable saveguard profile to run
`res://tests/diagnostics/measure_essential_recovery.gd`. Both legacy saves
must reopen, service payroll and clear the confirmed principal. To verify a
transport, return the original debt and paid files as
`{single,three}-{browser,cloud}-{debt,paid}.json` in that profile. Run again
with `-- returned` for byte comparison, repeated reloads and resumed service.
Only isolated review readers can accept those files. Do not use a live vault.

The recovery probe rehearses consent with a test-only offer. During a future
playtest, try stored equipment and cash before credit. Check that players can
describe cash due now, total debt, payroll priority and resale restrictions.
Decline, cancel, reopen, confirm once, interrupt before Apply and reload after
Apply. Verify the original assets and balances before Apply and the confirmed
receipt after it. No shipping consent screen is installed.

## Earlier retail control

The [original fixture](../../tests/fixtures/economy-policy.json) overrides only proposed
products, finishes and progression. Run all probes on one revision. To check the
lower neighbor too, copy the fixture outside Git, change only table_set to 800,
run the candidate command with that copy, a fresh directory and `--layouts seat`,
then pass that directory as `--alternative` to economy_retail. The 827 case is
a same-trace replay because it fails the catalog validator. Read retail.json for
per-phase cash, opportunities, returns and strategy paths. A/B are sensitivity
controls. The retail command checks the earlier policy against receipts.

Use the [US basket](../../tools/qualification/economy_us.csv) with its original
units. The $7 median sandwich maps to 200 coins. Movables use 12.5% of that scale.
A table with one chair uses three quarters of a two-chair kit at midpoint.
Styles inherit collection ratios. New paid goods need a matching basket key,
production capability and progression metadata. Supply a measured payback and
affordability window for productive additions. Missing references, no eligible
neighbor or inverted dining tiers fail review. Keep raw ratios through selection.
Below 100 use steps of 5, then 50, 100, 500 and 1000 at successive powers of ten.
Use the nearest eligible neighbor, breaking ties by trailing zeros then lower cost.
Never reprice wages, paid basis, refunds or balances through this grid.

Five-hour marginal income of 4880/h and ten minutes of starter payroll give a
seat window of 814–850. At minute nine 850 leaves 500. A 10-minute minimum
payback is a design choice. Maintain hiring, payroll and land tiers. Residential
work, rents and mixed listings cannot independently value café tiles or plots.

Only isolated models install a policy. Existing saves begin with zero XP.
Pending diners keep their reward through reload. Pre-policy diners earn none.
Five XP per checkout and one per successful manual cleanup unlock optional
goals at 0/25/75/150/250/375. Existing purchases remain available. Goals and
recipe prerequisites have no live menu binding. A closed build can explicitly
finance a missing essential for the exact shortfall with up to 50 per future
payment. Stored equivalents preclude borrowing. Sales stay blocked while owed.
The primary save path is excluded. A review-only checkout marker makes old
readers reject saves whose XP and debt they would otherwise discard. Test
cloud resaves, the player confirmation flow and current ownership integration
before any activation.
