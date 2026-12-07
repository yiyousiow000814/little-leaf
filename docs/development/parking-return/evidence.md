# Desktop parking return

## Fix

New desktop car departures now follow the west pavement to the existing parking link instead of a generic street endpoint. Register, chair and indoor replan use the same destination rule. No new route searches, saved fields, vehicle ownership changes or changes to foot traffic. An outdoor journey already in a save keeps its route.

[Route diagram](parking-return.mmd) · [Route distances and acceptance](parking-return.xlsx)

## Verification

The two paid visits are separate single-diner runs through Main. Guest 3 is explicitly assigned a car to exercise odd IDs; this is not a party test. The same west door to parking handoff route decreases from 12.50 to 8.02 tiles (guest 2), and from 22.02 to 8.02 tiles (guest 3). These are route lengths, not FPS or wall-clock measurements. Both candidate runs preserve the cashier payment, original car, and 12 save/reopen checkpoints. The legacy chair and indoor-replan routes and a saved outdoor return were also exercised. The automated parking, parking validation and street endpoints suites passed.

Rendered pathway clearance and the complete multi-passenger presentation remain separate acceptance. No deployment.
