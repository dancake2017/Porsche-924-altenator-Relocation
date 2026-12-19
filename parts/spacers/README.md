# Spacers

Three spacers for the alternator mounting, all with an 8.4 mm bore (M8 clearance). They're re-modelled in `spacers.py` from the STL files that were printed, using the sizes read from those STLs.

| File | Shape | Flange | Barrel | Total height |
|---|---|---|---|---|
| `spacer1_plain_20x67` | Plain tube | – | Ø20.0 | 67.0 |
| `spacer2_top_hat_33_flange` | Top hat | Ø33.0 × 4.0 | Ø24.1 | 19.0 |
| `spacer3_top_hat_31_flange` | Top hat | Ø31.0 × 4.0 | Ø21.3 | 26.7 |

All sizes are in mm. Change the `SPACERS` table and run `python spacers.py` to rebuild `models/`.

They fit the 924 Turbo alternator mount, with a top hat in each end boss. The 67 mm plain spacer sits on the bolt between one boss and the alternator's lower lug, and sets where the alternator sits along the bolt. See [the mount photo](../../docs/mount).

## Printing

The settings below are for the PETG test-fit prints. Final parts will be PA6-CF once the fit is confirmed.

### Test fit (Ender 3, PETG, Cura)

- Print flange-down (the plain tube upright). No supports, raft or brim.
- 25% honeycomb infill, 3 walls (1.2 mm), concentric top and bottom.
- Bed at 100 °C for the first layer, then 80 °C, with a slow first layer.
- Top hats: about 1 h 58 min and 14 g for both. Plain spacer: about 1 h 52 min and 13 g.
- Small upright holes often print 0.1–0.2 mm undersize. If the bore is tight on the bolt, ream it to 8.4.
