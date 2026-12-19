"""
Porsche 924 air intake rubber elbow (round end -> oval end, 30 deg).
Parametric CadQuery model. The angled breather stub with the hose clip is
deliberately left out: the car runs a catch can, so no breather port is needed.

Run:  python3 intake_boot.py
  -> models/intake_boot.step / models/intake_boot.stl     whole part
  -> viewer/round_cuff.json, middle.json, oval_cuff.json  meshes for the 3D viewer
  -> viewer/original.json                                 the unmodified part (ghost)

The part is split in three:
  * ROUND CUFF  - straight, round, with its clamp bead.
  * OVAL CUFF   - straight, oval, with its clamp bead.  Fixed at the datum.
  * MIDDLE PIPE - joins the two cuffs.  Its cross-section is reshaped for
                  clearance (see "middle pipe" below) while its flow area is
                  held constant.

Datum / coordinate system (mm)
  * Origin = centre of the OVAL end face.
  * X axis = centre-line of the long straight oval leg, pointing into the part.
  * Z axis = the oval's long (86 mm) axis, "up".
  * Y axis = Z x X; the bend goes towards +Y.
"""
import math
import os
import cadquery as cq

# ----------------------------------------------------------------- measured
CIRCUMFERENCE = 245.0   # outside circumference of BOTH ends
OVAL_LONG     = 86.0    # outside long axis of the oval end
BEND_DEG      = 30.0    # angle between round-end axis and oval-end axis
# Part standing on its round end on a flat surface (see docs/offset_to_measure.jpg):
RIM_A_X       = 77.5    # horizontal: round end outer edge (lean-away side) ->
                        # near/high end of the oval end-face rim ("A"), 75-80
RIM_B_Z       = 126.0   # height of the far/low rim end ("B") above the surface
RIM_B_X       = 118.0   # horizontal reading to B - NOT USED: a 30 deg face
                        # with A = 77.5 puts B at ~138 (likely a misread)
WALL          = 4.0     # rubber wall thickness
BEAD_POS      = 9.0     # end face -> bead centre (both ends)
STRAIGHT_PAST_BEAD = 10.0   # straight length after the bead

# ----------------------------------------------------------------- estimated
BEAD_R        = 1.5     # bead stands this far proud, width 2*BEAD_R

# ----------------------------------------------------------------- clearance mods
ROUND_Z_OFFSET = 20.0   # round end raised along Z (fuel distributor spacer)
FLATTEN        = True   # reshape the middle pipe (False = original shape)
MID_BOTTOM_Z   = None   # Z of the pipe bottom through the middle;
                        # None = level with the bottom of the round end
BOTTOM_HOLD    = (0.25, 0.55)  # fraction of the middle (0 = round end,
                        # 1 = oval end) over which the bottom is held up
VIA_POINTS     = []     # extra centre-line points (x, y, z) to reroute through
TANGENT_SCALE  = 0.55   # stiffness of the curve where it leaves each cuff
N_SECTIONS     = 32     # loft sections along the middle pipe
N_PROFILE      = 64     # points per cross-section


# ===================================================================== derived
def ellipse_perimeter(a, b):
    h = ((a - b) / (a + b)) ** 2
    return math.pi * (a + b) * (1 + 3 * h / (10 + math.sqrt(4 - 3 * h)))


def solve_minor(a, perim):
    lo, hi = 1.0, a
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ellipse_perimeter(a, mid) < perim else (lo, mid)
    return (lo + hi) / 2


V = cq.Vector
R_ROUND = CIRCUMFERENCE / (2 * math.pi)        # outside radius, round end
A_OVAL = OVAL_LONG / 2                         # outside half-height (Z), oval end
B_OVAL = solve_minor(A_OVAL, CIRCUMFERENCE)    # outside half-width (Y), oval end
CUFF = BEAD_POS + BEAD_R + STRAIGHT_PAST_BEAD  # straight cuff length
UP = V(0, 0, 1)

# Place the round end relative to the oval end from the measurements, which
# were taken with the part standing on its round end (frame "m": round end at
# origin, axis +Zm, bend towards +Ym, oval long axis along Xm).
_TH = math.radians(BEND_DEG)
# oval end-face centre: across from rim point A, height from rim point B,
# each moved half the in-plane oval width along the 30 deg face
OVAL_END_Y = RIM_A_X + B_OVAL * math.cos(_TH) - R_ROUND
OVAL_END_Z = RIM_B_Z + B_OVAL * math.sin(_TH)
_oval_m = V(0, OVAL_END_Y, OVAL_END_Z)
_oval_out_m = V(0, math.sin(_TH), math.cos(_TH))
_DATUM_M = cq.Plane(origin=_oval_m, xDir=-_oval_out_m, normal=V(1, 0, 0))

OVAL_END = V(0, 0, 0)
OVAL_OUT = V(-1, 0, 0)                         # oval end axis, out of the part
ROUND_END_ORIG = _DATUM_M.toLocalCoords(V(0, 0, 0))
ROUND_IN = (_DATUM_M.toLocalCoords(V(0, 0, 1)) - ROUND_END_ORIG).normalized()


# ============================================================ geometry helpers
def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def rotate(v, axis, ang):
    k = axis.normalized()
    return v * math.cos(ang) + k.cross(v) * math.sin(ang) + k * (k.dot(v) * (1 - math.cos(ang)))


def profile(c, n, up, hz, wy):
    """Closed elliptic spline: half-height hz along `up`, half-width wy across.
    Always starts at the top, so all sections loft without twisting."""
    side = n.cross(up).normalized()
    pts = [c + up * (hz * math.cos(f)) + side * (wy * math.sin(f))
           for f in (2 * math.pi * i / N_PROFILE for i in range(N_PROFILE))]
    return cq.Wire.assembleEdges([cq.Edge.makeSpline(pts, periodic=True)])


def ellipse(a, b, centre, normal, xdir):
    return cq.Wire.makeEllipse(a, min(b, a - 1e-3), centre, normal, xdir)


class Elbow:
    def __init__(self, round_z_offset, flatten):
        self.flatten = flatten
        self.round_end = ROUND_END_ORIG + V(0, 0, round_z_offset)
        self.p0 = self.round_end + ROUND_IN * CUFF          # middle start
        self.p1 = OVAL_END - OVAL_OUT * CUFF                # middle end
        self.bot_mid = (self.round_end.z - R_ROUND) if MID_BOTTOM_Z is None else MID_BOTTOM_Z
        self.area_round = math.pi * (R_ROUND - WALL) ** 2
        self.area_oval = math.pi * (A_OVAL - WALL) * (B_OVAL - WALL)

    # ---------------------------------------------------------- centre-line
    def centreline(self, n=400):
        pts = [self.p0] + [V(*p) for p in VIA_POINTS] + [self.p1]
        tans = [ROUND_IN] + [(pts[i + 1] - pts[i - 1]).normalized()
                             for i in range(1, len(pts) - 1)] + [OVAL_OUT]
        out = []
        for i in range(len(pts) - 1):
            k = (pts[i + 1] - pts[i]).Length * TANGENT_SCALE * 2
            m = n // (len(pts) - 1)
            for j in range(m + (1 if i == len(pts) - 2 else 0)):
                u = j / m
                h = (2*u**3 - 3*u**2 + 1, u**3 - 2*u**2 + u, -2*u**3 + 3*u**2, u**3 - u**2)
                out.append(pts[i] * h[0] + tans[i] * (k * h[1]) + pts[i + 1] * h[2] + tans[i + 1] * (k * h[3]))
        return out

    def frames(self):
        pts = self.centreline()
        s, t = [0.0], []
        for i in range(len(pts)):
            t.append((pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized())
            if i:
                s.append(s[-1] + (pts[i] - pts[i - 1]).Length)
        t[0], t[-1] = ROUND_IN, OVAL_OUT
        up = [UP]
        for i in range(1, len(pts)):           # rotation-minimising frame
            v1 = pts[i] - pts[i - 1]
            c1 = v1.dot(v1)
            xl = up[-1] - v1 * (2 / c1 * v1.dot(up[-1]))
            tl = t[i - 1] - v1 * (2 / c1 * v1.dot(t[i - 1]))
            v2 = t[i] - tl
            c2 = v2.dot(v2)
            up.append((xl - v2 * (2 / c2 * v2.dot(xl)) if c2 > 1e-12 else xl).normalized())
        # spread any leftover twist so the last section is exactly upright
        err = math.atan2(up[-1].cross(UP).dot(t[-1]), up[-1].dot(UP))
        up = [rotate(u, t[i], err * s[i] / s[-1]) for i, u in enumerate(up)]
        return pts, s, t, up

    # ---------------------------------------------------------- cross-section
    def section(self, u, p, up):
        """Outside (centre, half-height, half-width) at fraction u (0=round, 1=oval)."""
        if not self.flatten:
            su = smooth(u)
            return p, lerp(R_ROUND, A_OVAL, su), lerp(R_ROUND, B_OVAL, su)
        top = lerp(self.round_end.z + R_ROUND, A_OVAL, smooth(u))
        b0, b1 = self.round_end.z - R_ROUND, -A_OVAL
        u1, u2 = BOTTOM_HOLD
        bot = (self.bot_mid + (b0 - self.bot_mid) * (1 - smooth(u / u1))
               + (b1 - self.bot_mid) * smooth((u - u2) / (1 - u2)))
        hz = (top - bot) / 2
        area = lerp(self.area_round, self.area_oval, smooth(u))   # flow area held
        wy = area / (math.pi * (hz - WALL)) + WALL
        zc = (top + bot) / 2
        c = p + up * ((zc - p.z) / up.z)
        return c, hz, wy

    def sections(self):
        pts, s, t, up = self.frames()
        L, out, j = s[-1], [], 0
        for k in range(N_SECTIONS):
            target = L * k / (N_SECTIONS - 1)
            while j < len(s) - 1 and s[j] < target:
                j += 1
            u = target / L
            c, hz, wy = self.section(u, pts[j], up[j])
            if k == 0:
                c, hz, wy = self.p0, R_ROUND, R_ROUND
            if k == N_SECTIONS - 1:
                c, hz, wy = self.p1, A_OVAL, B_OVAL
            out.append((u, c, t[j], up[j] if 0 < k < N_SECTIONS - 1 else UP, hz, wy))
        return out

    # ---------------------------------------------------------- solids
    def middle(self, inset):
        wires = [profile(c, n, up, hz - inset, wy - inset)
                 for _, c, n, up, hz, wy in self.sections()]
        return cq.Solid.makeLoft(wires, False)

    def cuff(self, end, into, travel, hz, wy, inset, extend=0.0):
        w = profile(end - into * extend, travel, UP, hz - inset, wy - inset)
        return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), into * (CUFF + extend))

    def round_cuff(self, inset, extend=0.0):
        return self.cuff(self.round_end, ROUND_IN, ROUND_IN, R_ROUND, R_ROUND, inset, extend)

    def oval_cuff(self, inset, extend=0.0):
        return self.cuff(OVAL_END, -OVAL_OUT, OVAL_OUT, A_OVAL, B_OVAL, inset, extend)

    @staticmethod
    def bead(end, into, hz, wy):
        w = 2 * BEAD_R
        c = end + into * (BEAD_POS - BEAD_R)
        outer = ellipse(hz + BEAD_R, wy + BEAD_R, c, into, UP)
        inner = ellipse(hz - 2 * WALL, wy - 2 * WALL, c, into, UP)
        band = cq.Solid.extrudeLinear(cq.Face.makeFromWires(outer, [inner]), into * w)
        try:
            edges = sorted(band.Edges(), key=lambda e: -e.BoundingBox().DiagonalLength)[:2]
            band = band.fillet(BEAD_R * 0.95, edges)
        except Exception:
            pass
        return band

    def bore(self):
        return self.round_cuff(WALL, 2.0).fuse(self.oval_cuff(WALL, 2.0)).fuse(self.middle(WALL))

    def pieces(self):
        hole = self.bore()
        rc = self.round_cuff(0).fuse(self.bead(self.round_end, ROUND_IN, R_ROUND, R_ROUND)).cut(hole).clean()
        oc = self.oval_cuff(0).fuse(self.bead(OVAL_END, -OVAL_OUT, A_OVAL, B_OVAL)).cut(hole).clean()
        md = self.middle(0).cut(hole).clean()
        return rc, md, oc


def write_json(solid, path, tol, ang):
    verts, tris = solid.tessellate(tol, ang)
    v = ",".join(f"{c:.2f}".rstrip("0").rstrip(".") for p in verts for c in p.toTuple())
    f = ",".join(str(i) for t in tris for i in t)
    with open(path, "w") as fh:
        fh.write('{"v":[' + v + '],"f":[' + f + ']}')


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    e = Elbow(ROUND_Z_OFFSET, FLATTEN)
    rc, md, oc = e.pieces()
    part = rc.fuse(md).fuse(oc).clean()
    orig = Elbow(0.0, False)
    print(f"round end OD   : {2*R_ROUND:.2f} mm, oval end OD {2*A_OVAL:.2f} x {2*B_OVAL:.2f} mm")
    print(f"standing on round end: oval face centre offset {OVAL_END_Y:.2f}, height {OVAL_END_Z:.2f};"
          f" predicted B across = {RIM_A_X + 2*B_OVAL*math.cos(_TH):.1f} (read {RIM_B_X})")
    print(f"round end centre: ({e.round_end.x:.2f}, {e.round_end.y:.2f}, {e.round_end.z:.2f})"
          f"  axis out: ({-ROUND_IN.x:.4f}, {-ROUND_IN.y:.4f}, {-ROUND_IN.z:.4f})")
    print("section  u    centreZ  top    bottom  height  width   flow area mm2")
    for u, c, n, up, hz, wy in e.sections()[::4] + [e.sections()[-1]]:
        print(f"        {u:4.2f}  {c.z:6.1f}  {c.z+hz:6.1f}  {c.z-hz:6.1f}  {2*hz:6.1f}  {2*wy:6.1f}"
              f"  {math.pi*(hz-WALL)*(wy-WALL):7.0f}")
    print("bore volume  new %.0f cm3, original %.0f cm3" % (e.bore().Volume() / 1000, orig.bore().Volume() / 1000))
    print("valid:", part.isValid(), " rubber volume: %.0f mm3" % part.Volume())
    bb = part.BoundingBox()
    print(f"bbox X {bb.xmin:.1f}..{bb.xmax:.1f}  Y {bb.ymin:.1f}..{bb.ymax:.1f}  Z {bb.zmin:.1f}..{bb.zmax:.1f}")
    os.makedirs(os.path.join(here, "models"), exist_ok=True)
    cq.exporters.export(part, os.path.join(here, "models", "intake_boot.step"))
    cq.exporters.export(part, os.path.join(here, "models", "intake_boot.stl"), tolerance=0.05, angularTolerance=0.1)
    os.makedirs(os.path.join(here, "viewer"), exist_ok=True)
    for name, solid, tol, ang in (("round_cuff", rc, 0.2, 0.3), ("middle", md, 0.02, 0.05),
                                  ("oval_cuff", oc, 0.2, 0.3)):
        write_json(solid, os.path.join(here, "viewer", name + ".json"), tol, ang)
    write_json(orig.middle(0).fuse(orig.round_cuff(0)).fuse(orig.oval_cuff(0)).clean(),
               os.path.join(here, "viewer", "original.json"), 0.3, 0.3)
