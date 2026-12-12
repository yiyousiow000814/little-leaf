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
python -m tools.qualification.economy_report ../hours ../review --long-source ../long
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

## Calibration proposal for review

Use A as the next playtest. Keep meal income, payroll and expansion tiers fixed.
Ten minutes of starter wages leave 700 immediately spendable. Requiring about
100 more coins for seating targets the first ten minutes without enforcing a cash
floor. A ten-minute marginal payback at the measured 4600/hour gain implies
767 coins. With the [US basket](../../tools/qualification/economy_us.csv),
the median campus sandwich costs USD 7. The estimated table plus one chair costs
USD 231.555 at midpoint. Scaling by 200/7 gives 6616 coins before compression.
A uses 12% (794), B uses 15% (992) to stress slower saving. Both apply the same
factor to movable goods. Treat non-seating quotes as screens pending family tests.
Style ratios preserve existing collection premiums without promising faster service.
Observation ranges describe the sampled products, not confidence limits. One quote
cannot establish dispersion. Do not convert recurring rents, mixed land listings or
residential renovation work into café purchase prices without comparable dimensions.

A uses the roadmap thresholds at 5 XP per settlement, reaching levels 2–6 after
5, 15, 30, 50 and 75 payments. B tests longer gaps up to 180 payments. Milestones
suggest goals and do not lock existing inventory. A recipe can require mastered
ingredients and equipment independently. No XP is issued for editing. The offline
migration fence starts at the next guest ID and excludes old in-flight orders.
Before activation, bind pending reward snapshots and deduplication to the existing
save lifecycle and verify downgrade/resave behavior. The Python snapshot is only a
test fixture. Mastery, manual cleaning XP, reputation and collection bonuses are
outside the measured reward stream.
