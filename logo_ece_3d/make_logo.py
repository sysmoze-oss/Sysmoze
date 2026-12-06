"""Logo ECE (lettres traversant un anneau) -> STL pour impression 3D. Unites : mm."""
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity
import trimesh

R_OUT, RING_W = 40.0, 7.0        # anneau
H, W, S, GAP = 68.0, 24.0, 9.0, 3.0  # lettres : hauteur, largeur, epaisseur de trait, espacement
SHEAR = 0.18                     # inclinaison (italique)
Z_RING, Z_TEXT = 3.0, 5.0        # epaisseurs

def letter_E(x0):
    h = H / 2
    return unary_union([
        box(x0, -h, x0 + S, h),
        box(x0, h - S, x0 + W, h),
        box(x0, -S / 2, x0 + W * 0.85, S / 2),
        box(x0, -h, x0 + W, -h + S),
    ])

def chamfer_box(x0, y0, x1, y1, c):
    return Polygon([(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c),
                    (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)])

def letter_C(x0):
    h = H / 2
    outer = chamfer_box(x0, -h, x0 + W, h, 6)
    inner = chamfer_box(x0 + S, -h + S, x0 + W - S, h - S, 2)
    opening = box(x0 + S + 1, -h + S + 9, x0 + W + 1, h - S - 9)
    return outer.difference(inner).difference(opening)

total = 3 * W + 2 * GAP
x = -total / 2
text = unary_union([letter_E(x), letter_C(x + W + GAP), letter_E(x + 2 * (W + GAP))])
text = affinity.affine_transform(text, [1, SHEAR, 0, 1, 0, 0])
ring = Point(0, 0).buffer(R_OUT, 128).difference(Point(0, 0).buffer(R_OUT - RING_W, 128))

full = unary_union([ring, text])
assert full.geom_type == "Polygon", "le logo n'est pas d'un seul tenant"

def extrude(geom, z):
    polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    return [trimesh.creation.extrude_polygon(p, z) for p in polys]

# anneau (Z_RING) + lettres (Z_TEXT), fusionnes en un seul solide etanche
mesh = trimesh.boolean.union(extrude(ring, Z_RING) + extrude(text, Z_TEXT), engine="manifold")
assert mesh.is_watertight and mesh.body_count == 1
mesh.export(__file__.replace("make_logo.py", "logo_ECE.stl"))
print("dimensions (mm):", mesh.extents.round(1), "| etanche:", mesh.is_watertight, "| volume cm3:", round(mesh.volume / 1000, 1))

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
fig, ax = plt.subplots(figsize=(5, 5))
patch(ring, fc="#8a8f98", ec="none"); patch(text, fc="#c8102e", ec="#5a0010", lw=1.5)
ax.set_xlim(-55, 55); ax.set_ylim(-55, 55); ax.set_aspect("equal"); ax.axis("off")
fig.savefig(__file__.replace("make_logo.py", "apercu.png"), dpi=120, bbox_inches="tight")
