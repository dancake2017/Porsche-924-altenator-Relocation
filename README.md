# Porsche 924 alternator relocation

Parts and notes for relocating the alternator on a Porsche 924 and fitting a VW 1.8T alternator (Valeo, 14 V) to a Porsche 924. Everything is parametric [CadQuery](https://github.com/CadQuery/cadquery): each part is one Python script that writes its STEP and STL files. The intake elbow also has a parametric FreeCAD version, with the round and oval end heights in a spreadsheet: see [`parts/intake-elbow/freecad`](parts/intake-elbow/freecad) and its [cheat sheet](parts/intake-elbow/freecad/FREECAD_CHEATSHEET.md).

![Intake elbow preview](parts/intake-elbow/docs/preview.png)

## Parts

| Part | Folder | Status |
|---|---|---|
| Intake elbow, reshaped to clear the alternator | [`parts/intake-elbow`](parts/intake-elbow) | Baseline from measurements, with clearance changes. Rotatable 3D viewer included |
| Spacers: one plain, two top hats (M8 clearance) | [`parts/spacers`](parts/spacers) | Printed in PETG |
| 924 Turbo alternator mount, with spacers fitted | [`docs/mount`](docs/mount) | Test-fitted with the alternator. Photos only, not measured yet |
| Alternator | [`docs/alternator`](docs/alternator) | Part number recorded, first digits still to read |

## Alternator

| | |
|---|---|
| Source vehicle | VW 1.8T |
| Make | Valeo (made in France) |
| VW part number | `… 903 023 J`, with the first group of digits hidden in the photo |
| Valeo numbers on the label | SG9B013 · 2542241B · 002654 |
| Voltage | 14 V, with a built-in regulator |
| Current | 90 A (Valeo SG9B type; to confirm from the label) |
| Wiring | B+ to battery, D+ to charge lamp, **dedicated ground strap** (mounted on plastic spacers). See [wiring](docs/alternator/wiring.md) |
| Pulley | Steel, symmetrical, 10 mm V-belt, 63 mm diameter, 17 mm bore, 5 mm spacer behind it ([supplier](https://www.autoelectricsupplies.co.uk/index.php/p/63mm-diameter-17mm-bore)) |

![Alternator label](docs/alternator/label.jpg)

## Belt alignment

The 5 mm pulley spacer can't change: the shaft's machined face and the pulley-to-alternator clearance fix it. The alternator belt groove is aligned with the crank pulley by slotting the mount's fixing holes.

## Materials

- **Test fitting:** PETG prints. These are the prints on the car and in the photos now.
- **Final parts:** PA6-CF (carbon-fibre nylon), printed once test fitting is complete.

PA6-CF needs a hardened nozzle, because carbon fibre wears brass quickly. It also needs a dry filament, and is best printed in an enclosure. It shrinks differently from PETG, so check bores and fits on a first part before printing the full set.

## Mount

The 924 Turbo alternator mount, with the conversion spacers fitted for the VW alternator:

![924 Turbo alternator mount with spacers](docs/mount/turbo_mount_with_spacers.jpg)

Test fit with the VW alternator:

![Alternator test-fitted in the mount](docs/mount/alternator_test_fit.jpg)

## Measurements still needed

A printable version to take to the car: [docs/on-car-checklist.md](docs/on-car-checklist.md).

1. **Alternator lower lug:** width along the bolt, and any gap left on the far side once tightened. The 67 mm plain spacer fills the gap on the other side.
2. **Pulley:** distance from the middle of the groove to the mount's flat base (pulley is 63 mm, 10 mm belt).
3. **Top lug (adjuster):** spacing between its two holes, and their height above the long bolt.
4. **Mount:** outside diameter of the bosses.
5. **Belt clearance:** with the belt fitted, the gap between the belt and the nearest fixing bolt. The 5 mm pulley spacer is fixed, so any clash is fixed at the bolt.
6. **Alternator label:** the first group of digits of the VW part number, `… 903 023 J`.

## Build

```bash
pip install -r requirements.txt
python parts/intake-elbow/intake_boot.py
python parts/spacers/spacers.py
```

Each script writes into its own folder's `models/`. The GitHub Actions workflow runs both builds on every push and checks that every solid is valid.

## Licence

MIT. See [LICENSE](LICENSE).
