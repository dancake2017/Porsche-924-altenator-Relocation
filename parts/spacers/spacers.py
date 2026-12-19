"""Spacers for the Porsche 924 alternator conversion (M8 clearance).

Re-modelled in CadQuery from the STL files that were printed:
  Spacer 1 - 67mm plain - M8 clearance.stl
  Spacer 2 - top hat 33mm flange - M8 clearance.stl
  Spacer 3 - top hat 31mm flange - M8 clearance.stl
Sizes were read from those STLs (radius rings at each height), not guessed.

Run:  python spacers.py   -> models/<name>.step and models/<name>.stl
"""
import os
import cadquery as cq

BORE = 8.4  # M8 clearance

# name: (flange_d, flange_t, barrel_d, total_h); flange_d None = plain tube
SPACERS = {
    "spacer1_plain_20x67":         (None, 0.0, 20.0, 67.0),
    "spacer2_top_hat_33_flange":   (33.0, 4.0, 24.1, 19.0),
    "spacer3_top_hat_31_flange":   (31.0, 4.0, 21.3, 26.7),
}


def spacer(flange_d, flange_t, barrel_d, total_h, bore=BORE):
    body = cq.Workplane("XY").circle(barrel_d / 2).extrude(total_h)
    if flange_d:
        body = body.union(cq.Workplane("XY").circle(flange_d / 2).extrude(flange_t))
    return body.faces(">Z").workplane().hole(bore)


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
    os.makedirs(out, exist_ok=True)
    for name, dims in SPACERS.items():
        s = spacer(*dims)
        solid = s.val()
        bb = solid.BoundingBox()
        print(f"{name}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
              f"volume {solid.Volume():.0f} mm^3, valid: {solid.isValid()}")
        cq.exporters.export(s, os.path.join(out, name + ".step"))
        cq.exporters.export(s, os.path.join(out, name + ".stl"), tolerance=0.02, angularTolerance=0.1)
