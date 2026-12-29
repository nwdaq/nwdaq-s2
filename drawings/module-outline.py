#!/usr/bin/env python3
"""Generate the module outline drawings from the FreeCAD model of the generic
1-unit module (module-1vp_2.FCStd) and of the reference base and cover
modules: the top view with the outline, mounting
holes, inner compartment and O-ring groove, the A-A section through the
module walls with details of the groove and the bottom lip, and the A-A
sections of the reference base and cover modules closing a stack, with the
sections through their mounting holes, the position of the stacking
connectors in the top view, and the C-C sections through the connectors of a
module with a horizontal PCB and of one with a vertical PCB, and the W side view
of a 10 mm module with the example label (doc/assets/figures/label-example.svg,
a static drawing included as it is).

The module sides are named after the cardinal directions as seen in the top
view: north (N, +Y, up), south (S), east (E, +X, right) and west (W).

The geometry is read from the model (the body sketches and a slice of the
body), so the drawings follow the model when it changes. Dimension positions
are laid out here. Plain SVG elements only (no transforms, clip paths or
patterns), as WeasyPrint renders them reliably.

Runs inside FreeCAD (freecadcmd), which loads the PartDesign features of the
model; a plain Python interpreter would only see the sketches.

Usage: freecadcmd drawings/module-outline.py [output directory]
"""

import math
import os
import re
import sys

import FreeCAD
import Part

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "module-1vp_2.FCStd")

INK = "#222"
DIM = "#3465a4"  # Tango Sky Blue 2
HATCH = "#999"
THICK = 0.35
THIN = 0.18
FS = 3.0
FONT = 'font-family="Maple Mono, monospace" font-size="%g"' % FS
GAP = 0.8         # extension line gap from the object
OVERSHOOT = 1.2   # extension line past the dimension line
ARROW_L = 2.2
ARROW_W = 0.8

# Reference base and cover modules (nwdaq-s2-ref-base.FCStd,
# nwdaq-s2-ref-cover.FCStd): the height, the depth of the pocket milled out of
# the side facing the stack, the M4 thread and the counterbore for the DIN 912
# M4 head, as modelled there, used to place the dimensions.
# Stacking connector (Harting har-flex, 2 x 6 positions, 1.27 mm pitch), as
# placed on the nwdaq-s2-main-g4 PCB (J1 top side, J2 bottom side, same
# position): centre, row and pin positions in module coordinates (x east,
# y north), the body outline from the Harting 3D model, the locating pegs and
# the hold-down pads.
CONN_X, CONN_Y = -25.0, 15.0
# Rotated by 180 degrees from the nwdaq-s2-main-g4 placement: the a row on
# the W side, pins a1/b1 at the N end.
CONN_ROW_A, CONN_ROW_B = -28.0, -22.0   # pad centres of the a and b rows
CONN_PIN1_NORTH = True
CONN_PITCH = 1.27
CONN_PINS = 6
CONN_BODY = (7.4, 12.7)                 # W-E x N-S
CONN_PEG_DIA, CONN_PEG_SPACING = 1.6, 10.77
CONN_PAD = (1.6, 0.8)
CONN_MP = (2.55, 5.685, 2.5, 1.2)       # hold-down pad offsets and size

# Vertical stacking geometry. The har-flex stacking height of each connector is
# the distance from its PCB surface to the seating plane, where the mated male
# and female meet; the seating planes lie on the module faces: the female one on
# the top face, the male one on the bottom face (or slightly above it, taken up
# by the wiping length). The section is drawn through the contacts of the 3rd/4th
# pin pair, half a pitch N of the connector centre.
SECTION_Y = CONN_Y + CONN_PITCH / 2
HARTING = os.path.join(HERE, "..", "vendor", "harting")
MALE_MODEL = "1511012X601XXX_100210564MOD000C.STP"     # 15 11, stacking height 1.75 mm
FEMALE_MODEL = "1521012X601XXX_100210416MOD000C.STP"   # 15 21, stacking height 6.25 mm
MALE_STACK = 1.75
FEMALE_STACK = 6.25
# Module with a horizontal PCB built from the modelled connectors: 10 mm high,
# 1.6 mm PCB, the male seating plane 0.4 mm above the module bottom face.
H_HEIGHT = 10.0
H_PCB_T = 1.6
# Module with a vertical PCB and right angle connectors (simplified bodies of
# the straight connector width): the PCB on the W side of the connectors,
# between them and the compartment wall.
RA_HEIGHT = 30.0
RA_PCB_T = 1.2
RA_FEMALE_BODY = 6.25
RA_MALE_BODY = 5.0
RA_PIN_LENGTH = 5.0    # male contacts beyond the seating plane (as the 15 11 model)

LID_HEIGHT = 10.0
LID_POCKET = 5.0
THREAD = "M4"
THREAD_MAJOR = 4.0
CB_DIA = 8.0
CB_DEPTH = 4.4


# --- Model geometry ----------------------------------------------------------

def wire_points(wire, deflection=0.01):
	return [(p.x, p.y, p.z) for p in wire.discretize(Deflection=deflection)]


def load_model():
	doc = FreeCAD.openDocument(MODEL)
	get = doc.getObjectsByLabel

	def sketch_wires(label):
		return [wire_points(w) for w in get(label)[0].Shape.Wires]

	def bbox(points):
		xs = [p[0] for p in points]
		ys = [p[1] for p in points]
		return min(xs), min(ys), max(xs), max(ys)

	outline = sketch_wires("base-body-sketch")
	holes = [g for g in get("base-body-sketch")[0].Geometry if type(g).__name__ == "Circle"]
	# The body tip feature (the last one, cutting the top groove) is the whole body.
	body = get("top-gasket")[0].Shape
	section = [[(p[0], p[2]) for p in wire_points(w)]
		for w in body.slice(FreeCAD.Vector(0, 1, 0), 0.0)]

	m = {
		"outline": [[(p[0], p[1]) for p in w] for w in outline],
		"inner": [[(p[0], p[1]) for p in w] for w in sketch_wires("inner-compartment-sketch")],
		"groove": [[(p[0], p[1]) for p in w] for w in sketch_wires("top-lip-sketch")],
		"section": section,
		"holes": [(h.Center.x, h.Center.y, h.Radius) for h in holes],
		"zmin": body.BoundBox.ZMin,
		"zmax": body.BoundBox.ZMax,
		"half": body.BoundBox.XMax,
		"groove_depth": get("top-gasket")[0].Length.Value,
		"lip_height": get("bottom-lip")[0].Length.Value,
	}
	m["inner_half"] = bbox(m["inner"][0])[2]
	g = sorted(bbox(w)[2] for w in m["groove"])
	m["groove_in"], m["groove_out"] = g
	lip = sorted(bbox([(p[0], p[1]) for p in w])[2] for w in sketch_wires("bottom-lip-sketch"))
	m["lip_in"], m["lip_out"] = lip
	# Straight wall sides sit on the hole centre lines; the corner ears around
	# the holes and the concave fillets joining them to the sides.
	geo = get("base-body-sketch")[0].Geometry
	arcs = sorted({round(g.Radius, 3) for g in geo if type(g).__name__ == "ArcOfCircle"})
	m["ear_r"], m["fillet_r"] = arcs
	m["side"] = abs(geo[0].StartPoint.y)
	m["flat_half"] = abs(geo[0].StartPoint.x)   # end of the flat wall face
	inner_arcs = [g for g in get("inner-compartment-sketch")[0].Geometry
		if type(g).__name__ == "ArcOfCircle"]
	m["inner_r"] = inner_arcs[0].Radius
	m["fillets"] = [(g.Center.x, g.Center.y, g.Radius, g.FirstParameter, g.LastParameter)
		for g in geo if type(g).__name__ == "ArcOfCircle" and abs(g.Radius - m["fillet_r"]) < 1e-6]

	# Module bodies of any height, built from the module sketches like the
	# model (outline with holes, through compartment, top groove, bottom lip),
	# for the sections through the stacking connector.
	def face(label):
		f = Part.makeFace(get(label)[0].Shape.Wires, "Part::FaceMakerBullseye")
		f.translate(FreeCAD.Vector(0, 0, -f.BoundBox.ZMin))
		return f

	def prism(f, z0, z1):
		f = f.copy()
		f.translate(FreeCAD.Vector(0, 0, z0))
		return f.extrude(FreeCAD.Vector(0, 0, z1 - z0))

	faces = [face(l) for l in ("base-body-sketch", "inner-compartment-sketch", "top-lip-sketch", "bottom-lip-sketch")]

	def module_section(height, y):
		outline, inner, groove, lip = faces
		body = prism(outline, 0, height).cut(prism(inner, 0, height)) \
			.cut(prism(groove, height - m["groove_depth"], height)) \
			.fuse(prism(lip, -m["lip_height"], 0))
		return [[(p[0], p[2]) for p in wire_points(w)] for w in body.slice(FreeCAD.Vector(0, 1, 0), y)]

	m["module_section"] = module_section
	m["module_sections"] = {h: module_section(h, SECTION_Y) for h in (H_HEIGHT, RA_HEIGHT)}
	FreeCAD.closeDocument(doc.Name)

	# Harting har-flex models, sliced through the contacts, in their own
	# coordinates relative to the seating plane: the male model has its seating
	# plane at z = 0 (the insulator down to the PCB at z = -1.75, the contacts up
	# to z = 5.0) and the long axis along y; the female model mates along +y with
	# its top face (the seating plane) at YMax, its long axis along x and its
	# width centred along z. Stored as (across the rows, from the seating plane
	# towards the mating connector) loops.
	male = Part.read(os.path.join(HARTING, MALE_MODEL))
	m["male_section"] = [[(p[0], p[2]) for p in wire_points(w, 0.005)]
		for w in male.slice(FreeCAD.Vector(0, 1, 0), CONN_PITCH / 2)]
	female = Part.read(os.path.join(HARTING, FEMALE_MODEL))
	fb = female.BoundBox
	zc = (fb.ZMin + fb.ZMax) / 2
	m["female_section"] = [[(p[2] - zc, fb.YMax - p[1]) for p in wire_points(w, 0.005)]
		for w in female.slice(FreeCAD.Vector(1, 0, 0), CONN_PITCH / 2)]

	# Reference base and cover, from their own models (built from copies of the
	# module sketches): the A-A section through the W and E sides and the section
	# through the NW and NE mounting holes.
	def ref_sections(name):
		ref = FreeCAD.openDocument(os.path.join(HERE, name + ".FCStd"))
		shape = ref.getObjectsByLabel(name)[0].Shape
		hole_y = max(y for x, y, r in m["holes"])
		sections = [[[(p[0], p[2]) for p in wire_points(w)]
			for w in shape.slice(FreeCAD.Vector(0, 1, 0), y)] for y in (0.0, hole_y)]
		FreeCAD.closeDocument(ref.Name)
		return sections

	m["cover"], m["cover_hole"] = ref_sections("nwdaq-s2-ref-cover")
	m["base"], m["base_hole"] = ref_sections("nwdaq-s2-ref-base")
	return m


# --- SVG primitives (sheet coordinates, mm) -----------------------------------

def fmt(v):
	return ("%.2f" % v).rstrip("0").rstrip(".")


def polyline(pts, color=INK, width=THICK, dash=None, closed=False, fill="none"):
	tag = "polygon" if closed else "polyline"
	extra = ' stroke-dasharray="%s"' % dash if dash else ""
	return '<%s points="%s" fill="%s" stroke="%s" stroke-width="%g" stroke-linejoin="round" stroke-linecap="round"%s/>' % (
		tag, " ".join("%.3f,%.3f" % p for p in pts), fill, color, width, extra)


def line(a, b, color=INK, width=THIN, dash=None):
	return polyline([a, b], color, width, dash)


def text(x, y, s, anchor="middle", color=DIM, weight=None):
	w = ' font-weight="%s"' % weight if weight else ""
	return '<text x="%.3f" y="%.3f" text-anchor="%s" fill="%s" %s%s>%s</text>' % (
		x, y, anchor, color, FONT, w, s)


def arrow(tip, direction, color=DIM):
	"""Filled arrowhead with its tip at `tip`, pointing along `direction`."""
	dx, dy = direction
	n = math.hypot(dx, dy)
	dx, dy = dx / n, dy / n
	bx, by = tip[0] - dx * ARROW_L, tip[1] - dy * ARROW_L
	px, py = -dy * ARROW_W / 2, dx * ARROW_W / 2
	return polyline([tip, (bx + px, by + py), (bx - px, by - py)], color, 0.05, closed=True, fill=color)


def text_width(s):
	return len(s) * FS * 0.6


class View:
	"""Maps model coordinates (mm, y/z up) onto the sheet (mm, y down)."""

	def __init__(self, ox, oy, scale):
		self.ox, self.oy, self.s = ox, oy, scale

	def p(self, x, y):
		return (self.ox + x * self.s, self.oy - y * self.s)

	def pts(self, points):
		return [self.p(x, y) for x, y in points]


def sign(v):
	return 1 if v > 0 else -1


def ext_line(a, d, vertical):
	"""Extension line from object point a towards dimension line point d."""
	i = 1 if vertical else 0
	span = d[i] - a[i]
	if abs(span) <= GAP:
		return ""
	s = sign(span)
	start = list(a)
	end = list(a)
	start[i] = a[i] + s * GAP
	end[i] = d[i] + s * OVERSHOOT
	return line(tuple(start), tuple(end), DIM)


def hdim(v, x1, y1, x2, y2, yd, label, outside=False, text_side="right", tx=None):
	"""Horizontal dimension between model points (x1, y1) and (x2, y2), with the
	dimension line at model height yd. The text is centred unless placed at model
	x position tx (e.g. to keep it off a centre line)."""
	a, b = v.p(x1, y1), v.p(x2, y2)
	d1, d2 = v.p(x1, yd), v.p(x2, yd)
	out = [ext_line(a, d1, True), ext_line(b, d2, True)]
	if not outside:
		out += [line(d1, d2, DIM), arrow(d1, (-1, 0)), arrow(d2, (1, 0)),
			text(v.p(tx, 0)[0] if tx is not None else (d1[0] + d2[0]) / 2, d1[1] - GAP, label)]
	else:
		tail = ARROW_L + 2.5
		out += [line((d1[0] - tail, d1[1]), (d2[0] + tail, d2[1]), DIM),
			arrow(d1, (1, 0)), arrow(d2, (-1, 0))]
		if text_side == "right":
			out.append(text(d2[0] + tail + 0.6, d2[1] + FS * 0.35, label, "start"))
		else:
			out.append(text(d1[0] - tail - 0.6, d1[1] + FS * 0.35, label, "end"))
	return "\n".join(o for o in out if o)


def vdim(v, x1, y1, x2, y2, xd, label, outside=False, text_side="left", ty=None):
	"""Vertical dimension between model points (x1, y1) and (x2, y2), with the
	dimension line at model x position xd. The text stays horizontal
	(unidirectional dimensioning), beside the dimension line, at mid height
	unless placed at model height ty."""
	ty_model = ty
	a, b = v.p(x1, y1), v.p(x2, y2)
	d1, d2 = v.p(xd, y1), v.p(xd, y2)
	out = [ext_line(a, d1, False), ext_line(b, d2, False)]
	lo, hi = (d1, d2) if d1[1] > d2[1] else (d2, d1)  # lo: lower on the sheet
	if not outside:
		out += [line(d1, d2, DIM), arrow(lo, (0, 1)), arrow(hi, (0, -1))]
		ty = (d1[1] + d2[1]) / 2 + FS * 0.35
	else:
		tail = ARROW_L + 2.5
		out += [line((lo[0], lo[1] + tail), (hi[0], hi[1] - tail), DIM),
			arrow(lo, (0, -1)), arrow(hi, (0, 1))]
		ty = lo[1] + tail - 0.2
	if ty_model is not None:
		ty = v.p(0, ty_model)[1] + FS * 0.35
	if text_side == "left":
		out.append(text(d1[0] - 1.0, ty, label, "end"))
	else:
		out.append(text(d1[0] + 1.0, ty, label, "start"))
	return "\n".join(o for o in out if o)


def leader(v, x, y, tx, ty, label):
	"""Leader with its arrow on model point (x, y) and the label on a shelf
	starting at model point (tx, ty), running away from the arrow."""
	tip, elbow = v.p(x, y), v.p(tx, ty)
	anchor = "start" if elbow[0] >= tip[0] else "end"
	w = text_width(label) + 1.0
	shelf = (elbow[0] + w, elbow[1]) if anchor == "start" else (elbow[0] - w, elbow[1])
	tx_sheet = elbow[0] + 0.5 if anchor == "start" else elbow[0] - 0.5
	return "\n".join([
		polyline([tip, elbow, shelf], DIM, THIN),
		arrow(tip, (tip[0] - elbow[0], tip[1] - elbow[1])),
		text(tx_sheet, elbow[1] - GAP, label, anchor),
	])


def centerline(a, b):
	return line(a, b, INK, THIN, "6,1.2,0.8,1.2")


def hatch(loops, spacing=1.0):
	"""45 degree section hatching of the area enclosed by the loops (sheet
	coordinates, even-odd rule), as plain line segments."""
	r2 = math.sqrt(0.5)
	n = (r2, r2)    # normal of the hatch lines
	d = (r2, -r2)   # hatch line direction (up and to the right on the sheet)
	proj = [p[0] * n[0] + p[1] * n[1] for loop in loops for p in loop]
	out = []
	c = min(proj) + spacing / 2
	while c < max(proj):
		hits = []
		for loop in loops:
			for i in range(len(loop)):
				a, b = loop[i], loop[(i + 1) % len(loop)]
				ta = a[0] * n[0] + a[1] * n[1] - c
				tb = b[0] * n[0] + b[1] * n[1] - c
				if (ta < 0) != (tb < 0):
					t = ta / (ta - tb)
					hits.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
		hits.sort(key=lambda p: p[0] * d[0] + p[1] * d[1])
		for i in range(0, len(hits) - 1, 2):
			out.append(line(hits[i], hits[i + 1], HATCH, 0.12))
		c += spacing
	return "\n".join(out)


def clip_polygon(poly, xmin, ymin, xmax, ymax):
	"""Sutherland-Hodgman clip of a polygon to an axis aligned rectangle."""
	def clip(points, inside, cross):
		res = []
		for i in range(len(points)):
			cur, prev = points[i], points[i - 1]
			if inside(cur):
				if not inside(prev):
					res.append(cross(prev, cur))
				res.append(cur)
			elif inside(prev):
				res.append(cross(prev, cur))
		return res

	def at_x(x):
		return lambda a, b: (x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))

	def at_y(y):
		return lambda a, b: (a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y)

	for inside, cross in [
		(lambda p: p[0] >= xmin, at_x(xmin)), (lambda p: p[0] <= xmax, at_x(xmax)),
		(lambda p: p[1] >= ymin, at_y(ymin)), (lambda p: p[1] <= ymax, at_y(ymax))]:
		if not poly:
			break
		poly = clip(poly, inside, cross)
	return poly


def clip_segment(a, b, xmin, ymin, xmax, ymax):
	"""Liang-Barsky clip of a segment to an axis aligned rectangle."""
	t0, t1 = 0.0, 1.0
	dx, dy = b[0] - a[0], b[1] - a[1]
	for p, q in [(-dx, a[0] - xmin), (dx, xmax - a[0]), (-dy, a[1] - ymin), (dy, ymax - a[1])]:
		if p == 0:
			if q < 0:
				return None
		else:
			t = q / p
			if p < 0:
				t0 = max(t0, t)
			else:
				t1 = min(t1, t)
	if t0 > t1:
		return None
	return (a[0] + dx * t0, a[1] + dy * t0), (a[0] + dx * t1, a[1] + dy * t1)


def svg(name, width, height, body):
	return (
		'<?xml version="1.0" encoding="UTF-8"?>\n'
		'<!-- Generated by drawings/module-outline.py, do not edit. -->\n'
		'<svg xmlns="http://www.w3.org/2000/svg" width="%gmm" height="%gmm" viewBox="0 0 %g %g">\n'
		'<title>%s</title>\n'
		'<rect x="0" y="0" width="%g" height="%g" fill="#fff"/>\n'
		'%s\n</svg>\n' % (width, height, width, height, name, width, height, body))


# --- Drawings -----------------------------------------------------------------

def top_view(m):
	v = View(86, 82, 1.5)
	half, side, ear = m["half"], m["side"], m["ear_r"]
	out = []

	# Centre lines: the module axes and the mounting hole crosses.
	out.append(centerline(v.p(-half - 4, 0), v.p(half + 4, 0)))
	out.append(centerline(v.p(0, -half - 4), v.p(0, half + 4)))
	for x, y, r in m["holes"]:
		out.append(centerline(v.p(x - r - 1.5, y), v.p(x + r + 1.5, y)))
		out.append(centerline(v.p(x, y - r - 1.5), v.p(x, y + r + 1.5)))

	# Visible edges: outline with holes, the groove and the inner compartment.
	for w in m["outline"] + m["groove"] + m["inner"]:
		out.append(polyline(v.pts(w), closed=True))

	# Side names, inside the compartment next to each wall, off the centre lines.
	for label, x, y in [("N", 4, 25), ("S", 4, -27.5), ("E", 25, 2), ("W", -27.5, 2)]:
		lx, ly = v.p(x, y)
		out.append(text(lx, ly, label, "start", INK, "bold"))

	# Section line A-A, viewed towards +Y (from the south).
	for s in (-1, 1):
		a, b = v.p(s * (half - 1.5), 0), v.p(s * (half + 6), 0)
		out.append(line(a, b, INK, 0.6))
		tip = v.p(s * (half + 4.5), 5)
		out.append(line(v.p(s * (half + 4.5), 0), tip, INK, THIN))
		out.append(arrow(tip, (0, -1), INK))
		out.append(text(tip[0], tip[1] - 1.2, "A", color=INK, weight="bold"))

	# Overall size and mounting hole pitch.
	hx = abs(m["holes"][0][0])
	out.append(hdim(v, -hx, half, hx, half, half + 8, fmt(2 * hx)))
	out.append(hdim(v, -half, -side, half, -side, -half - 8, fmt(2 * half)))
	out.append(vdim(v, -half, -hx, -half, hx, -half - 10, fmt(2 * hx), text_side="left"))
	out.append(vdim(v, side, -half, side, half, half + 10, fmt(2 * half), text_side="right"))

	# Inner compartment.
	ih = m["inner_half"]
	out.append(hdim(v, -ih, 15, ih, 15, 15, fmt(2 * ih), tx=-8))

	# Holes and radii.
	x, y, r = sorted(m["holes"])[0]  # bottom left
	k = math.sqrt(0.5)
	out.append(leader(v, x + r * k, y + r * k, -24, -21, "4× Ø%s" % fmt(2 * r)))
	out.append(leader(v, side + ear * k, side + ear * k, half + 3, half + 4, "R%s" % fmt(ear)))
	cx, cy, fr, a0, a1 = [f for f in m["fillets"] if f[0] > 0 and f[1] > 0 and f[0] > f[1]][0]
	am = (a0 + a1) / 2
	out.append(leader(v, cx + fr * math.cos(am), cy + fr * math.sin(am), half + 2, 14, "R%s" % fmt(fr)))
	ir = m["inner_r"]
	icx = ih - ir
	out.append(leader(v, icx + ir * k, icx + ir * k, 19, 22, "R%s" % fmt(ir)))
	gm = (m["groove_in"] + m["groove_out"]) / 2
	out.append(leader(v, -28, gm, -26, 24, "O-ring groove"))

	return svg("Module outline, top view", 172, 164, "\n".join(out))


def section_loops(section, v, rect=None):
	"""Section polygons mapped onto the sheet, optionally clipped to a model
	rectangle (xmin, ymin, xmax, ymax), with their hatching and edges."""
	out = []
	loops = []
	for w in section:
		poly = clip_polygon(w, *rect) if rect else w
		if len(poly) >= 3:
			loops.append(v.pts(poly))
	out.append(hatch(loops))
	for w in section:
		for i in range(len(w) - 1):
			a, b = w[i], w[i + 1]
			if rect:
				seg = clip_segment(a, b, *rect)
				if seg is None:
					continue
				a, b = seg
			out.append(line(v.p(*a), v.p(*b), INK, THICK))
	return "\n".join(out)


def frame(v, rect, label=None, label_at=None):
	xmin, ymin, xmax, ymax = rect
	out = [polyline(v.pts([(xmin, ymin), (xmax, ymin), (xmax, ymax), (xmin, ymax)]),
		INK, THIN, "1.5,1", closed=True)]
	if label:
		lx, ly = v.p(*label_at)
		out.append(text(lx, ly, label, "start", INK, "bold"))
	return "\n".join(out)


def section_view(m):
	half, ih = m["side"], m["inner_half"]
	zmin, zmax = m["zmin"], m["zmax"]
	go, gi = m["groove_out"], m["groove_in"]
	lo, li = m["lip_out"], m["lip_in"]
	gd, lh = m["groove_depth"], m["lip_height"]
	out = []

	# Section A-A.
	v = View(75, 42, 1.5)
	out.append(section_loops(m["section"], v))
	out.append(centerline(v.p(0, zmin - 3), v.p(0, zmax + 3)))
	out.append(hdim(v, -half, 0, half, 0, zmin - 8, fmt(2 * half)))
	out.append(hdim(v, -ih, 10, ih, 10, 10, fmt(2 * ih), tx=-8))
	out.append(vdim(v, -half, 0, -half, zmax, -half - 9, fmt(zmax), text_side="left"))
	out.append(vdim(v, half, zmax, lo, zmin, half + 9, fmt(zmax - zmin), text_side="right"))
	rect_b = (-half - 1.5, zmax - 5, -ih + 2.5, zmax + 1)
	rect_c = (-half - 1.5, zmin - 0.6, -ih + 2.5, zmin + 5.4)
	out.append(frame(v, rect_b, "B", (rect_b[2] + 0.8, rect_b[3] - 1.5)))
	out.append(frame(v, rect_c, "C", (rect_c[2] + 0.8, rect_c[1] + 0.2)))
	for label, x in [("W", -half + 2), ("E", half - 2)]:
		lx, ly = v.p(x, zmax + 3)
		out.append(text(lx, ly, label, color=INK, weight="bold"))
	out.append(text(75, 66, "SECTION A-A", color=INK, weight="bold"))

	# Detail B: the O-ring groove on top of the wall.
	s = 6
	x0, y0 = 17, 90
	vb = View(x0 - rect_b[0] * s, y0 + rect_b[3] * s, s)
	label_y = y0 + 6 * s + 22
	out.append(section_loops(m["section"], vb, rect_b))
	out.append(frame(vb, rect_b))
	out.append(hdim(vb, -half, zmax, -go, zmax, zmax + 1.6, fmt(half - go), outside=True, text_side="left"))
	out.append(hdim(vb, -go, zmax - gd, -gi, zmax - gd, zmax + 1.6, fmt(go - gi)))
	out.append(hdim(vb, -half, zmax, -ih, zmax, zmax + 2.8, fmt(half - ih)))
	out.append(vdim(vb, -gi, zmax - gd, -ih, zmax, -ih + 0.9, fmt(gd), text_side="right"))
	out.append(text((vb.p(rect_b[0], 0)[0] + vb.p(rect_b[2], 0)[0]) / 2, label_y,
		"DETAIL B", color=INK, weight="bold"))

	# Detail C: the lip on the bottom of the wall.
	x0 = 93
	vc = View(x0 - rect_c[0] * s, y0 + rect_c[3] * s, s)
	out.append(section_loops(m["section"], vc, rect_c))
	out.append(frame(vc, rect_c))
	out.append(hdim(vc, -lo, zmin, -li, zmin, zmin - 1.4, fmt(lo - li)))
	out.append(hdim(vc, -half, 0, -lo, zmin, zmin - 2.5, fmt(half - lo), outside=True, text_side="left"))
	out.append(vdim(vc, -li, zmin, -ih, 0, -ih + 0.9, fmt(lh), text_side="right"))
	out.append(text((vc.p(rect_c[0], 0)[0] + vc.p(rect_c[2], 0)[0]) / 2, label_y,
		"DETAIL C", color=INK, weight="bold"))

	return svg("Module section", 150, label_y + 6, "\n".join(out))


def reference_view(m):
	half, ih = m["side"], m["inner_half"]
	h, d = LID_HEIGHT, LID_POCKET
	out = []

	# Reference cover: closed top, the pocket and the lip on the bottom.
	v = View(75, 30, 1.5)
	out.append(section_loops(m["cover"], v))
	out.append(centerline(v.p(0, -m["lip_height"] - 3), v.p(0, h + 3)))
	out.append(hdim(v, -half, h, half, h, h + 5, fmt(2 * half)))
	out.append(hdim(v, -ih, d / 2, ih, d / 2, d / 2, fmt(2 * ih), tx=-8))
	out.append(vdim(v, -half, 0, -half, h, -half - 9, fmt(h), text_side="left"))
	out.append(vdim(v, ih, 0, ih, d, half + 9, fmt(d), text_side="right"))
	out.append(vdim(v, ih, d, half, h, half + 9, fmt(h - d), text_side="right"))
	for label, x in [("W", -half - 3), ("E", half + 3)]:
		lx, ly = v.p(x, h + 1)
		out.append(text(lx, ly, label, color=INK, weight="bold"))
	out.append(text(75, 46, "REFERENCE COVER, SECTION A-A", color=INK, weight="bold"))

	# Reference base: the O-ring groove and the pocket on the top, closed bottom.
	v = View(75, 78, 1.5)
	out.append(section_loops(m["base"], v))
	out.append(centerline(v.p(0, -3), v.p(0, h + 3)))
	out.append(hdim(v, -half, 0, half, 0, -5, fmt(2 * half)))
	out.append(hdim(v, -ih, h - d / 2, ih, h - d / 2, h - d / 2, fmt(2 * ih), tx=-8))
	out.append(vdim(v, -half, 0, -half, h, -half - 9, fmt(h), text_side="left"))
	out.append(vdim(v, ih, h, ih, h - d, half + 9, fmt(d), text_side="right"))
	out.append(vdim(v, half, 0, ih, h - d, half + 9, fmt(h - d), text_side="right"))
	for label, x in [("W", -half - 3), ("E", half + 3)]:
		lx, ly = v.p(x, h + 1)
		out.append(text(lx, ly, label, color=INK, weight="bold"))
	out.append(text(75, 98, "REFERENCE BASE, SECTION A-A", color=INK, weight="bold"))

	# Sections through the NW mounting hole, cropped around it.
	hx = min(x for x, y, r in m["holes"])
	hr = m["holes"][0][2]
	rect = (hx - 6.5, -1.5, hx + 7, h + 0.5)
	s = 4
	top = 124
	label_y = top + (rect[3] - rect[1]) * s + 18

	v = View(14 - rect[0] * s, top + rect[3] * s, s)
	out.append(section_loops(m["cover_hole"], v, rect))
	out.append(centerline(v.p(hx, -1.2), v.p(hx, h + 1.2)))
	out.append(hdim(v, hx - CB_DIA / 2, h, hx + CB_DIA / 2, h, h + 2.2, "Ø" + fmt(CB_DIA)))
	out.append(vdim(v, hx + CB_DIA / 2, h - CB_DEPTH, hx + 6, h, hx + 7.6, fmt(CB_DEPTH), text_side="right"))
	out.append(vdim(v, hx + 6, 0, hx + CB_DIA / 2, h - CB_DEPTH, hx + 7.6, fmt(h - CB_DEPTH), text_side="right"))
	out.append(hdim(v, hx - hr, 0, hx + hr, 0, -1.8, "Ø" + fmt(2 * hr)))
	out.append(text(v.p(hx, 0)[0], label_y, "REFERENCE COVER, MOUNTING HOLE", color=INK, weight="bold"))

	v = View(82 - rect[0] * s, top + rect[3] * s, s)
	out.append(section_loops(m["base_hole"], v, rect))
	out.append(centerline(v.p(hx, -1.2), v.p(hx, h + 1.2)))
	# Thread convention: the major diameter as thin lines over the thread length.
	for sx in (-1, 1):
		out.append(line(v.p(hx + sx * THREAD_MAJOR / 2, 0), v.p(hx + sx * THREAD_MAJOR / 2, h), INK, THIN))
	out.append(leader(v, hx + THREAD_MAJOR / 2, h - 1.5, hx + 4.5, h + 2, THREAD))
	out.append(vdim(v, hx + 6, 0, hx + 6, h, hx + 7.6, fmt(h), text_side="right"))
	out.append(text(v.p(hx, 0)[0], label_y, "REFERENCE BASE, MOUNTING HOLE", color=INK, weight="bold"))

	return svg("Reference base and cover modules, sections", 150, label_y + 6, "\n".join(out))


def rect(v, cx, cy, w, h, color=INK, width=THIN, fill="none"):
	return polyline(v.pts([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2),
		(cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]), color, width, closed=True, fill=fill)


def circle(v, cx, cy, r, color=INK, width=THIN):
	x, y = v.p(cx, cy)
	return '<circle cx="%.3f" cy="%.3f" r="%.3f" fill="none" stroke="%s" stroke-width="%g"/>' % (
		x, y, r * v.s, color, width)


def connector_view(m):
	v = View(86, 82, 1.5)
	half = m["half"]
	out = []

	# Module outline and compartment for reference, thin.
	out.append(centerline(v.p(-half - 4, 0), v.p(half + 4, 0)))
	out.append(centerline(v.p(0, -half - 4), v.p(0, half + 4)))
	for w in m["outline"] + m["inner"]:
		out.append(polyline(v.pts(w), INK, THIN, closed=True))
	for label, x, y in [("N", 4, 25), ("S", 4, -27.5), ("E", 25, 2), ("W", -27.5, -6)]:
		lx, ly = v.p(x, y)
		out.append(text(lx, ly, label, "start", INK, "bold"))

	# Connector: body, pads of both rows, hold-down pads and locating pegs.
	cx, cy = CONN_X, CONN_Y
	out.append(rect(v, cx, cy, *CONN_BODY, INK, THICK))
	out.append(centerline(v.p(cx - 6, cy), v.p(cx + 6, cy)))
	out.append(centerline(v.p(cx, cy - 9), v.p(cx, cy + 9)))
	y0 = cy - (CONN_PINS - 1) * CONN_PITCH / 2
	y1 = cy + (CONN_PINS - 1) * CONN_PITCH / 2   # pin 1 row end
	if not CONN_PIN1_NORTH:
		y0, y1 = y1, y0
	for i in range(CONN_PINS):
		for row in (CONN_ROW_A, CONN_ROW_B):
			out.append(rect(v, row, y0 + i * CONN_PITCH, *CONN_PAD, INK, THIN, "#ddd"))
	dx, dy, w, h = CONN_MP
	for sx in (-1, 1):
		for sy in (-1, 1):
			out.append(rect(v, cx + sx * dx, cy + sy * dy, w, h, INK, THIN, "#ddd"))
		out.append(circle(v, cx, cy + sx * CONN_PEG_SPACING / 2, CONN_PEG_DIA / 2, INK, THICK))
	# Section line C-C through the connector centre, viewed towards +Y.
	for s in (-1, 1):
		a, b = v.p(s * (half - 1.5), SECTION_Y), v.p(s * (half + 6), SECTION_Y)
		out.append(line(a, b, INK, 0.6))
		tip = v.p(s * (half + 4.5), SECTION_Y + 5)
		out.append(line(v.p(s * (half + 4.5), SECTION_Y), tip, INK, THIN))
		out.append(arrow(tip, (0, -1), INK))
		out.append(text(tip[0], tip[1] - 1.2, "C", color=INK, weight="bold"))
	pin1 = y1
	out.append(leader(v, CONN_ROW_A - CONN_PAD[0] / 2, pin1, -36, 26, "a1"))
	out.append(leader(v, CONN_ROW_B + CONN_PAD[0] / 2, pin1, -12, 26, "b1"))

	# Position of the connector centre from the module centre.
	out.append(hdim(v, cx, cy + 9, 0, 0, half - 4, fmt(-cx)))
	out.append(vdim(v, cx + CONN_BODY[0] / 2, cy, 0, 0, -6, fmt(cy), text_side="right", ty=cy / 2))
	ya = min(y0, y1)
	out.append(hdim(v, CONN_ROW_A, ya - 1, CONN_ROW_B, ya - 1, cy - 11, fmt(abs(CONN_ROW_A - CONN_ROW_B))))
	out.append(vdim(v, cx + 4, cy - CONN_PEG_SPACING / 2, cx + 4, cy + CONN_PEG_SPACING / 2, cx + 8,
		fmt(CONN_PEG_SPACING), text_side="right", ty=cy + 3))

	return svg("Stacking connector position, top view", 172, 164, "\n".join(out))


def filled(v, x0, z0, x1, z1, fill, width=THIN, dash=None):
	return polyline(v.pts([(x0, z0), (x1, z0), (x1, z1), (x0, z1)]), INK, width, dash,
		closed=True, fill=fill)


def loops_path(v, loops, fill, dash=None):
	"""Closed loops as one even-odd filled path (sheet coordinates)."""
	d = " ".join("M" + " L".join("%.3f,%.3f" % v.p(*p) for p in loop) + " Z" for loop in loops if len(loop) > 2)
	extra = ' stroke-dasharray="%s"' % dash if dash else ""
	return '<path d="%s" fill="%s" fill-rule="evenodd" stroke="%s" stroke-width="%g" stroke-linejoin="round"%s/>' % (
		d, fill, INK, 0.1, extra)


def place(loops, cx, seat):
	"""Connector section loops placed with their centre at x = cx and their
	seating plane at height seat. Both connectors mate downwards from the
	seating plane: the female body and the male contacts lie below it, the male
	insulator above it (as stored by load_model)."""
	return [[(cx + a, seat - b) for a, b in loop] for loop in loops]


def connector_section(m, height, vertical):
	"""C-C section through the stacking connector, the W part of the module:
	a horizontal PCB with the modelled straight connectors, or a vertical PCB
	with simplified right angle connectors. The seating planes lie on the
	module faces; the connectors of the modules above and below are dashed."""
	s = 3
	rect = (-36.5, -m["lip_height"] - 0.5, 3, height + 0.5)
	ztop = height + 10
	v = View(4 + 50 * s, 14 + ztop * s, s)
	out = []
	half, ih = m["side"], m["inner_half"]
	cx, w = CONN_X, CONN_BODY[0]
	x0, x1 = cx - w / 2, cx + w / 2

	out.append(section_loops(m["module_sections"][height], v, rect))
	out.append(centerline(v.p(0, -12), v.p(0, ztop)))
	out.append(centerline(v.p(cx, -12), v.p(cx, ztop)))

	pcb_fill, conn_fill = "#cfd8c8", "#e4e4e4"
	if not vertical:
		# Female seated on the top face, the PCB below it, the male below the PCB.
		pt = height - FEMALE_STACK
		pb = pt - H_PCB_T
		male_seat = pb - MALE_STACK
		out.append(filled(v, -ih + 0.2, pb, rect[2], pt, pcb_fill, THICK))
		out.append(loops_path(v, place(m["female_section"], cx, height), conn_fill))
		out.append(loops_path(v, place(m["male_section"], cx, male_seat), conn_fill))
		# The mating connectors of the modules above and below.
		out.append(loops_path(v, place(m["male_section"], cx, height + male_seat), "none", "0.6,0.4"))
		out.append(loops_path(v, place(m["female_section"], cx, 0), "none", "0.6,0.4"))
		out.append(leader(v, -8, pt, -6, pt + 2.5, "PCB"))
		out.append(vdim(v, -4, pb, -4, pt, -2.5, fmt(H_PCB_T), outside=True, text_side="right"))
		out.append(vdim(v, x1, pt, x1, height, -16.5, fmt(FEMALE_STACK), text_side="right"))
		out.append(vdim(v, x1, male_seat, -12, pb, -16.5, fmt(MALE_STACK), text_side="right"))
		out.append(vdim(v, x0, male_seat, -half, 0, -half - 5, fmt(male_seat), outside=True, text_side="left"))
		labels = [("female 15 21", x1, height - 1.5, -9, height + 2.5),
			("male 15 11", x1, male_seat - 3, -9, -6)]
		bottom_z = -13
	else:
		# Vertical PCB on the W side of the connectors, between them and the
		# compartment wall, right angle connectors with their seating planes on
		# the module faces.
		px0, px1 = x0 - RA_PCB_T, x0
		out.append(filled(v, px0, 0.3, px1, height - 0.3, pcb_fill, THICK))
		out.append(filled(v, x0, height - RA_FEMALE_BODY, x1, height, conn_fill))
		out.append(filled(v, x0, 0, x1, RA_MALE_BODY, conn_fill))
		out.append(filled(v, cx - 1.2, -RA_PIN_LENGTH, cx + 1.2, 0, conn_fill))
		# The mating connectors of the modules above and below.
		out.append(filled(v, cx - 1.2, height - RA_PIN_LENGTH, cx + 1.2, height, "none", THIN, "1.2,0.8"))
		out.append(filled(v, x0, height, x1, height + RA_MALE_BODY, "none", THIN, "1.2,0.8"))
		out.append(filled(v, x0, -FEMALE_STACK, x1, 0, "none", THIN, "1.2,0.8"))
		out.append(leader(v, px1, height / 2, -12, height / 2 + 3, "vertical PCB"))
		out.append(hdim(v, px0, height / 2 - 4, px1, height / 2 - 4, height / 2 - 4, fmt(RA_PCB_T), outside=True))
		out.append(hdim(v, -ih, height / 2 - 8, x0, height / 2 - 8, height / 2 - 8, fmt(x0 + ih), outside=True))
		labels = [("right angle female", x1, height - RA_FEMALE_BODY / 2, -12, height - RA_FEMALE_BODY / 2 + 2.5),
			("right angle male", x1, RA_MALE_BODY / 2, -12, RA_MALE_BODY / 2 + 2.5)]
		bottom_z = -13
	for label, x, z, tx, tz in labels:
		out.append(leader(v, x, z, tx, tz, label))

	out.append(vdim(v, -half, 0, -half, height, -half - 12, fmt(height), text_side="left"))
	out.append(hdim(v, cx, ztop - 3, 0, ztop - 3, ztop - 3, fmt(-cx)))
	lx, ly = v.p(-half + 2, height + 3)
	out.append(text(lx, ly, "W", color=INK, weight="bold"))
	title = "SECTION C-C, %s MODULE, %s PCB" % (fmt(height) + " mm", "VERTICAL" if vertical else "HORIZONTAL")
	bottom = v.p(0, bottom_z)[1]
	out.append(text(v.p(-23.5, 0)[0], bottom + 12, title, color=INK, weight="bold"))
	return svg(title.title(), v.p(rect[2], 0)[0] + 4, bottom + 18, "\n".join(out))


LABEL = os.path.join(HERE, "..", "doc", "assets", "figures", "label-example.svg")
LABEL_SIZE = (40.0, 8.0)
SIDE_HEIGHT = 10.0


def nested_svg(path, x, y, w, h):
	"""Include an SVG file as a nested <svg> element placed in the sheet
	rectangle (x, y, w, h), keeping its own viewBox."""
	src = open(path, encoding="utf-8").read()
	vb = re.search(r'viewBox="([^"]+)"', src).group(1)
	body = src[src.index(">", src.index("<svg")) + 1:src.rindex("</svg>")]
	body = re.sub(r"<title>.*?</title>", "", body, flags=re.S)
	return '<svg x="%.3f" y="%.3f" width="%.3f" height="%.3f" viewBox="%s">%s</svg>' % (x, y, w, h, vb, body)


def side_west_view(m):
	"""W side view of a 10 mm module with the label centred on the flat face.
	Seen from the W, the N side is on the left."""
	s = 2
	h = SIDE_HEIGHT
	half, flat, lip = m["half"], m["flat_half"], m["lip_out"]
	v = View(100, 40 + h * s, s)

	def p(y, z):
		return v.p(-y, z)

	out = []
	out.append(polyline([p(-half, 0), p(half, 0), p(half, h), p(-half, h)], closed=True))
	out.append(polyline([p(-lip, 0), p(-lip, -m["lip_height"]), p(lip, -m["lip_height"]), p(lip, 0)]))
	for y in (-flat, flat):
		out.append(line(p(y, 0), p(y, h), INK, THIN))
	for x, y, r in m["holes"]:
		if x < 0:
			for d in (-r, r):
				out.append(line(p(y + d, 0), p(y + d, h), INK, THIN, "1,0.8"))
			out.append(centerline(p(y, -2), p(y, h + 2)))
	out.append(centerline(p(0, -3), p(0, h + 3)))

	lw, lh = LABEL_SIZE
	a = p(lw / 2, (h + lh) / 2)
	out.append(nested_svg(LABEL, a[0], a[1], lw * s, lh * s))

	out.append(hdim(v, -lw / 2, (h + lh) / 2, lw / 2, (h + lh) / 2, h + 4, fmt(lw)))
	out.append(hdim(v, -flat, h, flat, h, h + 9, fmt(2 * flat)))
	out.append(hdim(v, -half, 0, half, 0, -5, fmt(2 * half)))
	out.append(vdim(v, -half, 0, -half, h, -half - 5, fmt(h), text_side="left"))
	# (dimension helpers work in unmirrored model x: +x is on the right, the S side)
	out.append(vdim(v, lw / 2, (h - lh) / 2, lw / 2, (h + lh) / 2, lw / 2 + 6, fmt(lh), text_side="right"))
	for label, y in (("N", half - 2), ("S", -half + 2)):
		lx, ly = p(y, h + 3)
		out.append(text(lx, ly, label, color=INK, weight="bold"))
	out.append(text(100, v.p(0, -5)[1] + 12, "W SIDE VIEW, 10 mm MODULE", color=INK, weight="bold"))
	return svg("W side view with label", 200, v.p(0, -5)[1] + 18, "\n".join(out))


def main():
	# freecadcmd passes its own name and the script path as the first arguments.
	args = sys.argv[sys.argv.index(__file__) + 1:] if __file__ in sys.argv else sys.argv[1:]
	outdir = args[0] if args else os.path.join(HERE, "..", "doc", "assets", "figures")
	os.makedirs(outdir, exist_ok=True)
	m = load_model()
	for name, content in [("module-outline.svg", top_view(m)), ("module-section.svg", section_view(m)),
			("reference-section.svg", reference_view(m)),
			("connector-position.svg", connector_view(m)),
			("connector-section.svg", connector_section(m, H_HEIGHT, False)),
			("connector-section-vertical.svg", connector_section(m, RA_HEIGHT, True)),
			("side-west.svg", side_west_view(m))]:
		with open(os.path.join(outdir, name), "w", encoding="utf-8") as f:
			f.write(content)


# freecadcmd runs the script as a module named after the file.
if __name__ in ("__main__", "module-outline"):
	main()
