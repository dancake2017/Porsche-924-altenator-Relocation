# Porsche 924 intake elbow

A parametric 3D model of the rubber air intake elbow from a Porsche 924: the 30° bend that joins a round end (Ø78 mm) to an oval end (86 × 69.5 mm). It's built in [CadQuery](https://github.com/CadQuery/cadquery), so every size is a number at the top of one Python script.

This version is reshaped for engine-bay clearance. The round end is raised 20 mm, and the middle of the pipe is flattened from tall to wide, which lifts its underside by 24 mm. The flow area stays the same all along the pipe.

![Model preview](docs/preview.png)

## Files

| Path | What it is |
|---|---|
| `models/intake_boot.step` | Solid model for CAD (Fusion 360, FreeCAD, SolidWorks…) |
| `models/intake_boot.stl` | Mesh for 3D printing |
| `intake_boot.py` | The parametric source; rebuilds everything above |
| `viewer/` | A rotatable 3D viewer (three.js), with the original shape as a ghost outline |
| `docs/` | Measurement notes and a photo comparison |
| `freecad/IntakeElbow.FCStd` | Parametric FreeCAD model, with the end heights in a spreadsheet |
| `freecad/intake_elbow.py` | FreeCAD port of `intake_boot.py`; the FreeCAD model rebuilds from it |
| `freecad/FREECAD_CHEATSHEET.md` | How to set up, change and export the FreeCAD model |

## FreeCAD

`freecad/IntakeElbow.FCStd` is a live, parametric version of the elbow for FreeCAD (tested on 26.3). It's built by `freecad/intake_elbow.py`, a port of `intake_boot.py` to FreeCAD's own geometry tools, with the same datum, sizes and flow-area rule. With the default values it matches the CadQuery build: round end at (158.5, 12.3, 20.0), internal volume 644 cm³.

The end heights are in the **Params** spreadsheet:

| Alias | Default | Effect |
|---|---|---|
| `RoundZOffset` | 20 mm | Raises the round end along Z (`ROUND_Z_OFFSET`) |
| `OvalZOffset` | 0 mm | Raises the oval end along Z |

Edit the value, then press Ctrl+R to rebuild. The other clearance settings (`Flatten`, mid-pipe bottom, bottom hold) are properties on the Elbow object.

Before the first use, copy `freecad/intake_elbow.py` into your FreeCAD Mod folder, or the model opens but won't rebuild. See [the FreeCAD cheat sheet](freecad/FREECAD_CHEATSHEET.md) for this and for exporting.

## Build

```bash
pip install -r requirements.txt
python intake_boot.py
```

This writes `models/intake_boot.step`, `models/intake_boot.stl` and the viewer meshes, and prints the end positions, the cross-section along the pipe and the internal volume. The GitHub Actions workflow runs the same build on every push and checks the solid is valid.

To open the viewer locally:

```bash
cd viewer && python -m http.server 8000
# then open http://localhost:8000
```

## Datum

All exported files use this coordinate system (mm):

- **Origin:** centre of the oval end face.
- **X:** centre-line of the straight oval leg, pointing into the part.
- **Z:** the oval's long (86 mm) side, up.
- **Y:** Z × X; the bend goes towards +Y.

| | Centre | Axis (pointing out of the part) |
|---|---|---|
| Oval end face | (0, 0, 0) | (−1, 0, 0) |
| Round end face | (158.5, 12.3, 20.0) | (0.866, 0.5, 0), 30° from X towards +Y |

## The part in three pieces

- **Round cuff:** straight, round, 20.5 mm long with its clamp bead.
- **Oval cuff:** straight, oval, 20.5 mm long with its clamp bead. Fixed at the datum.
- **Middle pipe:** joins the cuffs. Its centre-line and cross-section can be reshaped without moving the ends.

## Original part

Photos of the original Porsche 924 rubber intake elbow that the model is measured from. The angled breather stub with the hose clip is left out of the model on purpose: the car runs a catch can instead, so the elbow needs no breather connection.

| | | |
|---|---|---|
| ![Side, from above](docs/original/01_side_top.jpg) | ![Top view](docs/original/02_top_view.jpg) | ![Side with breather stub](docs/original/03_side_with_breather.jpg) |
| Side, from above | Top view | Side, with breather stub |
| ![Round end, side](docs/original/04_round_end_side.jpg) | ![Round end](docs/original/05_round_end.jpg) | ![Oval end](docs/original/06_oval_end.jpg) |
| Round end, from the side | Round end (Ø78) | Oval end (86 × 69.5) |
| ![Standing on round end](docs/original/07_side_on_standing.jpg) | ![Protractor](docs/original/08_protractor_30deg.jpg) | ![Measuring A](docs/original/09_measuring_A.jpg) |
| Standing on its round end (overlay photo) | 30° face angle, by protractor | Measuring rim end A (75–80 mm) |

## Measurements

Taken from the original part.

| | |
|---|---|
| Outside circumference, both ends | 245 mm → round Ø78.0, oval 86.0 × 69.5 |
| Angle between the end faces | 30° (protractor) |
| Wall thickness | 4.0 mm |
| End face to bead centre | 9 mm, then 10 mm straight before the pipe turns |
| Part standing on its round end: near rim end A, across from the round end edge | 77.5 mm (75–80) |
| Same: far rim end B, height | 126 mm |
| → oval end-face centre | 68.6 mm across, 143.4 mm high |

The horizontal reading to rim end B (118 mm) isn't used. A 30° face with A at 77.5 puts B at about 138 mm, which also matches the photos. See [docs/offset_to_measure.jpg](docs/offset_to_measure.jpg) for how A and B are measured, and [docs/model_over_photo.jpg](docs/model_over_photo.jpg) for the original-shape model laid over a photo of the part.

Estimated, not measured: the clamp beads (1.5 mm proud, 3 mm wide).

## Clearance changes

| Setting | Value | Effect |
|---|---|---|
| `ROUND_Z_OFFSET` | 20 mm | Round end raised along Z, to suit a fuel distributor spacer |
| `FLATTEN` | on | Middle section turns from tall-in-Z to wide-in-Y (about 69 × 87 mm) |
| `MID_BOTTOM_Z` | level with round end bottom (Z −19) | Pipe underside held up, where it was at Z −43 |
| `BOTTOM_HOLD` | 0.25–0.55 | Stretch of the pipe over which the underside is held up |
| `VIA_POINTS` | none | Extra centre-line points to reroute the pipe around something |

The inner flow area blends smoothly from the round end (3,847 mm²) to the oval end (3,770 mm²) and never narrows in between. Internal volume is 644 cm³, against 639 cm³ for the original shape.

## Not included

- The angled breather stub with the hose clip. It was removed because the car runs a catch can, so the elbow has no breather port.
- The small moulded plug on the side.

## Printing

The original part is rubber, so a flexible filament such as TPU (95A or softer) is the natural choice. Print it with the oval end face down (the X = 0 face), and check the clamp beads print cleanly at your layer height.

## Licence

[MIT](LICENSE).
