# FreeCAD cheat sheet: intake elbow

How to open, change and export the parametric intake elbow in FreeCAD (tested on FreeCAD 26.3, Windows).

## Files

| File | What it is |
|---|---|
| `IntakeElbow.FCStd` | The FreeCAD document: a `Params` spreadsheet and the `Elbow` solid |
| `intake_elbow.py` | The geometry code. A FreeCAD port of `../intake_boot.py` (the CadQuery original), with the same datum and sizes |

## One-time setup

FreeCAD rebuilds the `Elbow` object from `intake_elbow.py`, so it has to be able to find that file. Copy it into your FreeCAD user Mod folder:

```powershell
New-Item -ItemType Directory -Force "$env:APPDATA\FreeCAD\v26-3\Mod\IntakeElbow"
Copy-Item .\intake_elbow.py "$env:APPDATA\FreeCAD\v26-3\Mod\IntakeElbow\" -Force
```

The folder name follows your FreeCAD version (`v26-3` for 26.3). To find it, paste this into the Python console (View → Panels → Python console):

```python
App.getUserAppDataDir()
```

If you skip this step, the file still opens and shows the last saved shape, but it won't rebuild. The Report view then shows an error like `No module named 'intake_elbow'`.

**After editing `intake_elbow.py`, copy it to the Mod folder again and restart FreeCAD.**

## Changing the end heights

1. Open `IntakeElbow.FCStd`.
2. Double-click **Params** in the model tree.
3. Edit the value in column B:

   | Cell | Alias | Default | Effect |
   |---|---|---|---|
   | B2 | `RoundZOffset` | 20 mm | Raises the round end along Z |
   | B3 | `OvalZOffset` | 0 mm | Raises the oval end along Z |

   Negative values lower the end. Type a plain number (`15`) or one with units (`=15 mm`).
4. Press **Ctrl+R** (Recompute). A rebuild takes about a minute, so FreeCAD looks frozen while it runs.

## Other settings

Select **Elbow** in the tree, open the **Data** tab of the property panel, and look under the **Elbow** group:

| Property | Default | What it does |
|---|---|---|
| `RoundZOffset`, `OvalZOffset` | from Params | Driven by the spreadsheet (marked with a blue *f(x)*). To set them by hand, right-click → Expression → clear it |
| `Flatten` | true | Reshapes the middle pipe from tall to wide, for clearance. Set to false for the original shape |
| `AutoMidBottom` | true | Holds the pipe underside level with the bottom of the round end |
| `MidBottomZ` | −19 mm | Height of the pipe underside through the middle. Only used when `AutoMidBottom` is false |
| `BottomHoldStart` / `BottomHoldEnd` | 0.25 / 0.55 | The stretch of pipe (0 = round end, 1 = oval end) over which the underside is held up |

The flow area stays the same all along the pipe whatever you set. The pipe gets wider when it's made lower.

## Datum

The same coordinate system as the CadQuery model:

- **Origin:** centre of the oval end face, when `OvalZOffset` = 0.
- **X:** along the oval leg, into the part.
- **Z:** up, along the oval's 86 mm side.
- **Y:** the bend goes towards +Y.

Round end face centre, with the defaults: (158.5, 12.3, 20.0).

## Exporting

Select **Elbow** in the tree first, then:

| For | Menu | Choose |
|---|---|---|
| CAD (Fusion, SolidWorks…) | File → Export… (Ctrl+E) | STEP with colors (`*.step`) |
| 3D printing | File → Export… | STL Mesh (`*.stl`) |

For a finer STL mesh, use the Mesh Design workbench instead: Meshes → Create mesh from shape → Standard, set the surface deviation to 0.05 mm, then export the mesh.

## Measuring

- **Bounding box:** select Elbow, then Data tab → Shape → expand it, or in the Python console run `App.ActiveDocument.Elbow.Shape.BoundBox`
- **Distance:** Tools → Measure, then click two points or edges
- **Volume:** `App.ActiveDocument.Elbow.Shape.Volume` (mm³) in the Python console

## Handy shortcuts

| Keys | Does |
|---|---|
| Ctrl+R | Recompute |
| V, F | Fit all |
| 0 | Isometric view |
| 1 / 3 / 7 | Front / right / top view |
| V, 3 | Wireframe (useful to see the bore) |
| Space | Show or hide the selected object |
| Ctrl+Shift+P | Python console |
| Middle-drag | Pan |
| Middle + left drag, or right-drag | Rotate (depends on the navigation style, bottom right of the window) |

## Building without the GUI

From PowerShell, rebuild the document and export a STEP file. Run this in the `freecad` folder:

```powershell
& "$env:LOCALAPPDATA\Programs\FreeCAD 26.3\bin\freecadcmd.exe" -c "import sys; sys.path.insert(0,'.'); import intake_elbow as ie; d=ie.make_document('IntakeElbow.FCStd'); d.Elbow.Shape.exportStep('intake_boot_freecad.step')"
```

`make_document()` writes a new document with the default values (20 mm and 0 mm).

## Troubleshooting

| Problem | Fix |
|---|---|
| `No module named 'intake_elbow'` in the Report view | Do the one-time setup above, then restart FreeCAD |
| The Elbow has a red mark and doesn't update | Open View → Panels → Report view and read the error. Very large offsets can make the loft fail |
| Recompute does nothing | Mark the object as changed (right-click Elbow → Mark to recompute), then press Ctrl+R |
| A Start Part / New Body task panel pops up | That's the Part Design workbench. Close the panel or switch to the Part workbench. It doesn't affect the model |
