"""Logo e.c.e. (lettrage rond du logo ECE, incline, traversant un anneau) -> STL. Unites : mm."""
import math
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
from shapely import affinity
import trimesh

R, S = 14.0, 5.0            # lettres : rayon (axe du trait) et epaisseur du trait
STEP = 37.0                 # entraxe des lettres
OPEN = 42                   # demi-ouverture des lettres a droite (degres)
DOT_R = 2.4                 # rayon des points
R_OUT, RING_W = 46.0, 7.0   # anneau
SHEAR = 0.16                # inclinaison (italique)
OUTLINE = 3.5               # debord du socle autour des lettres
Z_BASE, Z_RING, Z_TEXT = 2.0, 3.5, 5.5   # hauteurs : socle, anneau, lettres

def arc(cx):
    pts = [(cx + R * math.cos(math.radians(a)), R * math.sin(math.radians(a)))
           for a in range(OPEN, 361 - OPEN, 3)]
    return LineString(pts).buffer(S / 2, 16)

def letter(cx, bar):
    parts = [arc(cx), Point(cx + R + S / 2 + 2.2, -R - S / 2 + DOT_R).buffer(DOT_R, 32)]
    if bar:
        parts.append(LineString([(cx - R, 0), (cx + R * 0.9, 0)]).buffer(S / 2, 16))
    return unary_union(parts)

text = unary_union([letter(-STEP, True), letter(0, False), letter(STEP, True)])
text = affinity.translate(text, -(text.bounds[0] + text.bounds[2]) / 2, 0)
text = affinity.affine_transform(text, [1, SHEAR, 0, 1, 0, 0])
ring = Point(0, 0).buffer(R_OUT, 128).difference(Point(0, 0).buffer(R_OUT - RING_W, 128))
base = unary_union([text.buffer(OUTLINE, 16), ring])
assert base.geom_type == "Polygon", "le logo n'est pas d'un seul tenant"

def extrude(geom, z):
    polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    return [trimesh.creation.extrude_polygon(p, z) for p in polys]

mesh = trimesh.boolean.union(extrude(base, Z_BASE) + extrude(ring, Z_RING) + extrude(text, Z_TEXT),
                             engine="manifold")
assert mesh.is_watertight and mesh.body_count == 1
mesh.export(__file__.replace("make_logo.py", "logo_ECE.stl"))
print("dimensions (mm):", mesh.extents.round(1), "| etanche:", mesh.is_watertight,
      "| volume cm3:", round(mesh.volume / 1000, 1))

# apercu
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch
def patch(g, **k):
    for p in ([g] if g.geom_type == "Polygon" else g.geoms):
        v, c = [], []
        for r in [p.exterior, *p.interiors]:
            pts = list(r.coords); v += pts
            c += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(v, c), **k))
fig, ax = plt.subplots(figsize=(6, 5))
patch(base, fc="#0f2f6b", ec="none"); patch(ring, fc="#3a62b5", ec="none")
patch(text, fc="white", ec="#9aa7c2", lw=1)
ax.set_xlim(-68, 68); ax.set_ylim(-55, 55); ax.set_aspect("equal"); ax.axis("off")
fig.savefig(__file__.replace("make_logo.py", "apercu.png"), dpi=120, bbox_inches="tight")
