# Changelog

## 2026-12-21
- Added a parametric FreeCAD model of the intake elbow in `parts/intake-elbow/freecad/`: `IntakeElbow.FCStd`, built by `intake_elbow.py`, a FreeCAD port of `intake_boot.py`.
- New parameters in its Params spreadsheet: `RoundZOffset` (round end height, default 20 mm) and `OvalZOffset` (oval end height, new, default 0 mm).
- Added a FreeCAD cheat sheet covering setup, parameters, export and shortcuts.

## 2026-12-19
- Noted that the breather stub is left out because the car runs a catch can.
- Added photos of the original intake elbow to `parts/intake-elbow/docs/original/`.
- Added alternator current (90 A, Valeo SG9B, to confirm) and wiring notes, including a dedicated ground strap because the alternator sits on plastic spacers.
- Pulley spacer fixed at 5 mm (shaft machined face and pulley-to-alternator clearance). Belt alignment is to come from slotting the mount.
- Material plan: PETG for test fitting, PA6-CF for the final printed parts.
- Recorded the pulley: steel, symmetrical, 10 mm V-belt, 63 mm diameter, 17 mm bore, with a 5 mm spacer on the VAG alternator shaft.
- Moved to the Porsche-924-altenator-Relocation repository, with full history.
- The 67 mm plain spacer fills the gap between one boss and the alternator's lower lug.
- Repository becomes the Porsche 924 alternator relocation. The intake elbow moves to `parts/intake-elbow/`.
- Added spacers (one plain 20 × 67 mm, top hats with 33 mm and 31 mm flanges, M8 clearance) as a parametric CadQuery model in `parts/spacers/`.
- Added a photo of the 924 Turbo alternator mount with the spacers fitted.
- Recorded the alternator: VW 1.8T, Valeo SG9B013, VW part number ending 903 023 J.
- Ends placed from measurements of the original part, standing on its round end: near rim end A 77.5 mm across, far rim end B 126 mm high, oval face at 30° (protractor).
- Clearance version: round end raised 20 mm in Z (fuel distributor spacer); middle pipe flattened from tall-in-Z to wide-in-Y with its bottom held at Z −19, flow area kept the same along the pipe.
- Datum moved to the oval end face: X along the oval leg, Z up the oval's long side.
- Cuffs set to 9 mm from end face to bead centre plus 10 mm straight; 4 mm wall.
- First parametric model: round Ø78 to 86 × 69.5 oval, 30° between end axes, from 245 mm circumference at both ends.
