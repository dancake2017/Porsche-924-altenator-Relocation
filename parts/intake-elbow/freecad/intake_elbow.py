"""
Porsche 924 intake elbow - FreeCAD port of parts/intake-elbow/intake_boot.py
(the CadQuery original in dancake2017/Porsche-924-altenator-Relocation).

Same geometry and datum as the CadQuery script:
  Origin = centre of the oval end face (before OvalZOffset), X into the part
  along the oval leg, Z = the oval's long axis (up), bend towards +Y.

Adds a parametric FeaturePython object "IntakeElbow" whose properties are
driven from the spreadsheet "Params":
  RoundZOffset - round end raised along Z (CadQuery ROUND_Z_OFFSET, default 20)
  OvalZOffset  - oval end raised along Z (new, default 0)
Edit the cells in Params and press Recompute (Ctrl+R).

This file must be importable when the .FCStd is opened: keep a copy in
%APPDATA%\\FreeCAD\\v26-3\\Mod\\IntakeElbow\\ (installed for you).
"""
import math
import FreeCAD as App
import Part

V = App.Vector

# ----------------------------------------------------------------- measured
CIRCUMFERENCE = 245.0
OVAL_LONG = 86.0
BEND_DEG = 30.0
RIM_A_X = 77.5
RIM_B_Z = 126.0
WALL = 4.0
BEAD_POS = 9.0
STRAIGHT_PAST_BEAD = 10.0
BEAD_R = 1.5
TANGENT_SCALE = 0.55
N_SECTIONS = 32
N_PROFILE = 64


# ------------------------------------------------------------- vector helpers
def nz(v):
    v = V(v)
    v.normalize()
    return v


def ellipse_perimeter(a, b):
    h = ((a - b) / (a + b)) ** 2
    return math.pi * (a + b) * (1 + 3 * h / (10 + math.sqrt(4 - 3 * h)))


def solve_minor(a, perim):
    lo, hi = 1.0, a
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ellipse_perimeter(a, mid) < perim else (lo, mid)
    return (lo + hi) / 2


R_ROUND = CIRCUMFERENCE / (2 * math.pi)
A_OVAL = OVAL_LONG / 2
B_OVAL = solve_minor(A_OVAL, CIRCUMFERENCE)
CUFF = BEAD_POS + BEAD_R + STRAIGHT_PAST_BEAD
UP = V(0, 0, 1)

_TH = math.radians(BEND_DEG)
OVAL_END_Y = RIM_A_X + B_OVAL * math.cos(_TH) - R_ROUND
OVAL_END_Z = RIM_B_Z + B_OVAL * math.sin(_TH)
# measurement frame -> datum frame (cq.Plane.toLocalCoords equivalent)
_O = V(0, OVAL_END_Y, OVAL_END_Z)
_X = nz(V(0, -math.sin(_TH), -math.cos(_TH)))
_Zp = V(1, 0, 0)
_Y = _Zp.cross(_X)


def _to_local(p):
    d = p - _O
    return V(d.dot(_X), d.dot(_Y), d.dot(_Zp))


OVAL_OUT = V(-1, 0, 0)
ROUND_END_ORIG = _to_local(V(0, 0, 0))
ROUND_IN = nz(_to_local(V(0, 0, 1)) - ROUND_END_ORIG)


def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def rotate(v, axis, ang):
    k = nz(axis)
    return v * math.cos(ang) + k.cross(v) * math.sin(ang) + k * (k.dot(v) * (1 - math.cos(ang)))


def profile(c, n, up, hz, wy):
    side = nz(n.cross(up))
    pts = [c + up * (hz * math.cos(f)) + side * (wy * math.sin(f))
           for f in (2 * math.pi * i / N_PROFILE for i in range(N_PROFILE))]
    bs = Part.BSplineCurve()
    bs.interpolate(pts, PeriodicFlag=True)
    return Part.Wire([bs.toShape()])


def ellipse_wire(a, b, centre, normal, xdir):
    b = min(b, a - 1e-3)
    side = nz(normal.cross(xdir))
    e = Part.Ellipse(centre + xdir * a, centre + side * b, centre)
    return Part.Wire([e.toShape()])


class Elbow:
    def __init__(self, round_z_offset=20.0, oval_z_offset=0.0, flatten=True,
                 mid_bottom_z=None, bottom_hold=(0.25, 0.55), via_points=()):
        self.flatten = flatten
        self.bottom_hold = bottom_hold
        self.via = [V(*p) for p in via_points]
        self.round_end = ROUND_END_ORIG + V(0, 0, round_z_offset)
        self.oval_end = V(0, 0, oval_z_offset)
        self.p0 = self.round_end + ROUND_IN * CUFF
        self.p1 = self.oval_end - OVAL_OUT * CUFF
        self.bot_mid = (self.round_end.z - R_ROUND) if mid_bottom_z is None else mid_bottom_z
        self.area_round = math.pi * (R_ROUND - WALL) ** 2
        self.area_oval = math.pi * (A_OVAL - WALL) * (B_OVAL - WALL)

    def centreline(self, n=400):
        pts = [self.p0] + self.via + [self.p1]
        tans = [ROUND_IN] + [nz(pts[i + 1] - pts[i - 1]) for i in range(1, len(pts) - 1)] + [OVAL_OUT]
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
            t.append(nz(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]))
            if i:
                s.append(s[-1] + (pts[i] - pts[i - 1]).Length)
        t[0], t[-1] = ROUND_IN, OVAL_OUT
        up = [UP]
        for i in range(1, len(pts)):
            v1 = pts[i] - pts[i - 1]
            c1 = v1.dot(v1)
            xl = up[-1] - v1 * (2 / c1 * v1.dot(up[-1]))
            tl = t[i - 1] - v1 * (2 / c1 * v1.dot(t[i - 1]))
            v2 = t[i] - tl
            c2 = v2.dot(v2)
            up.append(nz(xl - v2 * (2 / c2 * v2.dot(xl)) if c2 > 1e-12 else xl))
        err = math.atan2(up[-1].cross(UP).dot(t[-1]), up[-1].dot(UP))
        up = [rotate(u, t[i], err * s[i] / s[-1]) for i, u in enumerate(up)]
        return pts, s, t, up

    def section(self, u, p, up):
        if not self.flatten:
            su = smooth(u)
            return p, lerp(R_ROUND, A_OVAL, su), lerp(R_ROUND, B_OVAL, su)
        oz = self.oval_end.z
        top = lerp(self.round_end.z + R_ROUND, oz + A_OVAL, smooth(u))
        b0, b1 = self.round_end.z - R_ROUND, oz - A_OVAL
        u1, u2 = self.bottom_hold
        bot = (self.bot_mid + (b0 - self.bot_mid) * (1 - smooth(u / u1))
               + (b1 - self.bot_mid) * smooth((u - u2) / (1 - u2)))
        hz = (top - bot) / 2
        area = lerp(self.area_round, self.area_oval, smooth(u))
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

    def middle(self, inset):
        wires = [profile(c, n, up, hz - inset, wy - inset) for _, c, n, up, hz, wy in self.sections()]
        return Part.makeLoft(wires, True, False)

    def cuff(self, end, into, travel, hz, wy, inset, extend=0.0):
        w = profile(end - into * extend, travel, UP, hz - inset, wy - inset)
        return Part.Face(w).extrude(into * (CUFF + extend))

    def round_cuff(self, inset, extend=0.0):
        return self.cuff(self.round_end, ROUND_IN, ROUND_IN, R_ROUND, R_ROUND, inset, extend)

    def oval_cuff(self, inset, extend=0.0):
        return self.cuff(self.oval_end, -OVAL_OUT, OVAL_OUT, A_OVAL, B_OVAL, inset, extend)

    @staticmethod
    def bead(end, into, hz, wy):
        w = 2 * BEAD_R
        c = end + into * (BEAD_POS - BEAD_R)
        outer = Part.Face(ellipse_wire(hz + BEAD_R, wy + BEAD_R, c, into, UP)).extrude(into * w)
        inner = Part.Face(ellipse_wire(hz - 2 * WALL, wy - 2 * WALL, c, into, UP)).extrude(into * w)
        band = outer.cut(inner)
        try:
            edges = sorted(band.Edges, key=lambda e: -e.BoundBox.DiagonalLength)[:2]
            band = band.makeFillet(BEAD_R * 0.95, edges)
        except Exception:
            pass
        return band

    def bore(self):
        return self.round_cuff(WALL, 2.0).fuse(self.oval_cuff(WALL, 2.0)).fuse(self.middle(WALL))

    def part(self):
        hole = self.bore()
        rc = self.round_cuff(0).fuse(self.bead(self.round_end, ROUND_IN, R_ROUND, R_ROUND))
        oc = self.oval_cuff(0).fuse(self.bead(self.oval_end, -OVAL_OUT, A_OVAL, B_OVAL))
        md = self.middle(0)
        solid = rc.fuse(md).fuse(oc).cut(hole).removeSplitter()
        return solid


# ======================================================= FreeCAD parametric object
class IntakeElbowFeature:
    def __init__(self, obj):
        obj.Proxy = self
        self.setup(obj)

    def setup(self, obj):
        props = [
            ("App::PropertyDistance", "RoundZOffset", 20.0, "Round end raised along Z"),
            ("App::PropertyDistance", "OvalZOffset", 0.0, "Oval end raised along Z"),
            ("App::PropertyBool", "Flatten", True, "Reshape middle pipe for clearance (False = original shape)"),
            ("App::PropertyBool", "AutoMidBottom", True, "Hold the pipe bottom level with the round end bottom"),
            ("App::PropertyDistance", "MidBottomZ", -19.0, "Pipe bottom Z through the middle (when AutoMidBottom is off)"),
            ("App::PropertyFloat", "BottomHoldStart", 0.25, "Fraction where the bottom hold starts (0 = round end)"),
            ("App::PropertyFloat", "BottomHoldEnd", 0.55, "Fraction where the bottom hold ends (1 = oval end)"),
        ]
        for typ, name, val, doc in props:
            if name not in obj.PropertiesList:
                obj.addProperty(typ, name, "Elbow", doc)
                setattr(obj, name, val)

    def onDocumentRestored(self, obj):
        obj.Proxy = self
        self.setup(obj)

    def execute(self, obj):
        e = Elbow(round_z_offset=float(obj.RoundZOffset),
                  oval_z_offset=float(obj.OvalZOffset),
                  flatten=obj.Flatten,
                  mid_bottom_z=None if obj.AutoMidBottom else float(obj.MidBottomZ),
                  bottom_hold=(obj.BottomHoldStart, obj.BottomHoldEnd))
        obj.Shape = e.part()

    def dumps(self):
        return None

    def loads(self, state):
        return None


def make_document(path=None):
    doc = App.newDocument("IntakeElbow")
    sheet = doc.addObject("Spreadsheet::Sheet", "Params")
    rows = [("RoundZOffset", "20 mm", "Round end raised along Z (mm)"),
            ("OvalZOffset", "0 mm", "Oval end raised along Z (mm)")]
    sheet.set("A1", "Parameter"); sheet.set("B1", "Value"); sheet.set("C1", "Notes")
    for i, (name, val, note) in enumerate(rows, start=2):
        sheet.set(f"A{i}", name)
        sheet.set(f"B{i}", "=" + val)
        sheet.set(f"C{i}", note)
        sheet.setAlias(f"B{i}", name)
    sheet.setColumnWidth("C", 260)
    doc.recompute()

    obj = doc.addObject("Part::FeaturePython", "Elbow")
    IntakeElbowFeature(obj)
    obj.setExpression("RoundZOffset", "Params.RoundZOffset")
    obj.setExpression("OvalZOffset", "Params.OvalZOffset")
    if App.GuiUp:
        obj.ViewObject.Proxy = 0
    doc.recompute()
    if path:
        doc.saveAs(path)
    return doc
