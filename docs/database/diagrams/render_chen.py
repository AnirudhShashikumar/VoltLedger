"""Render the VoltLedger Chen sheets from the M2 Markdown catalogues."""
from html import escape
from math import hypot
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WIDTH, HEIGHT = 960, 505

ENTITY_SIZE = (150, 46)
DIAMOND_SIZE = (126, 70)

WEAK_OWNERS = {
    "METER_READING": "R07",
    "TARIFF_SLAB": "R11",
    "BILL_ITEM": "R13",
    "COMPLAINT_EVENT": "R20",
}
COMPOSITES = {
    "Reading slot": ("Reading kind", "Slot month"),
    "Target descriptor": ("Target type", "Target reference"),
}
LABELS = {
    "USER_ACCOUNT": "USER ACCOUNT",
    "ENROLLMENT_INVITATION": "ENROLLMENT INVITATION",
    "METER_READING": "METER READING",
    "TARIFF_VERSION": "TARIFF VERSION",
    "TARIFF_SLAB": "TARIFF SLAB",
    "BILL_ITEM": "BILL ITEM",
    "COMPLAINT_EVENT": "COMPLAINT EVENT",
    "AUDIT_EVENT": "AUDIT EVENT",
}
SUPPORT = {"USER_ACCOUNT", "ENROLLMENT_INVITATION"}

# Centre coordinates. Each relationship entry is (diamond centre, end-A label
# offset, end-B label offset). A single float reverses or widens the default
# normal offset. A tuple moves a specific label by (dx, dy) from its anchor.
PANELS = {
    "identity-and-metering": (
        "Identity and metering",
        "Invitations, lifetime ownership and measured readings",
        {"USER_ACCOUNT": (505, 110), "ENROLLMENT_INVITATION": (814, 265),
         "CONSUMER": (302, 265), "METER": (302, 438), "METER_READING": (790, 438)},
        {"R01": ((394, 176), -14, -14),
         "R02": ((556, 265), 15, -15),
         "R03": ((721, 133), -14, -14),
         "R04": ((582, 184), (0, 7), (-22, 22)),
         "R05": ((302, 353), 16, -16),
         "R06": ((115, 438), (-3, -13), (-3, 9)),
         "R07": ((539, 438), 15, -15)},
    ),
    "billing-and-tariffs": (
        "Billing and tariffs",
        "Both reading roles pin an observation. Energy lines pin their tariff slab.",
        {"METER": (129, 124), "METER_READING": (129, 384), "BILL": (477, 237),
         "TARIFF_VERSION": (800, 116), "TARIFF_SLAB": (818, 377), "BILL_ITEM": (478, 450)},
        {"R08": ((303, 128), 14, -16),
         "R09": ((290, 249), -15, -15),
         "R10": ((304, 379), 14, 15),
         "R11": ((832, 233), -15, -15),
         "R12": ((617, 145), 16, 16),
         "R13": ((484, 352), 17, -17),
         "R14": ((648, 431), 15, -15)},
    ),
    "payments-and-audit": (
        "Payments and audit",
        "A posting has one bill and actor. Audit targets are historical descriptors.",
        {"BILL": (122, 195), "PAYMENT": (475, 195),
         "USER_ACCOUNT": (829, 195), "AUDIT_EVENT": (829, 431)},
        {"R15": ((292, 195), 15, -15), "R16": ((660, 195), -15, 15),
         "R22": ((829, 310), 16, -16)},
    ),
    "complaints-and-history": (
        "Complaints and history",
        "A complaint starts with an OPEN event and keeps each subsequent transition.",
        {"CONSUMER": (106, 119), "BILL": (106, 238), "METER": (106, 366),
         "COMPLAINT": (471, 238), "COMPLAINT_EVENT": (825, 238),
         "USER_ACCOUNT": (825, 440)},
        {"R17": ((283, 119), 15, 14),
         "R18": ((283, 238), 15, -15),
         "R19": ((283, 366), -15, -15),
         "R20": ((648, 238), 15, -15),
         "R21": ((825, 342), -16, 16)},
    ),
    "report-overview": (
        "VoltLedger · Chen ER overview",
        "Core workflow for Fig. 4.1. See the complete sheet for every attribute and relationship.",
        {"CONSUMER": (104, 125), "METER": (402, 125), "BILL": (700, 125),
         "PAYMENT": (700, 345), "TARIFF_VERSION": (547, 456),
         "METER_READING": (402, 345), "COMPLAINT": (104, 345)},
        {"R05": ((253, 125), 34, -34), "R07": ((402, 235), -17, 17),
         "R08": ((551, 125), 34, -34), "R12": ((547, 251), 18, -18),
         "R15": ((700, 235), 17, -17), "R17": ((104, 235), 17, -17)},
    ),
}

# Endpoints are routed to separate ports where roles share the same entity pair.
PORTS = {
    ("R03", 0): (580, 109), ("R03", 1): (831, 242),
    ("R04", 0): (739, 252), ("R04", 1): (526, 133),
    ("R06", 0): (227, 422), ("R06", 1): (227, 454),
    ("R09", 0): (204, 370), ("R09", 1): (402, 232),
    ("R10", 0): (204, 399), ("R10", 1): (428, 260),
    ("R17", 1): (408, 215), ("R19", 1): (420, 261),
}


def table_row(line):
    return [field.strip() for field in line.strip().strip("|").split("|")]


def read_model():
    relations = {}
    for line in (ROOT / "RELATIONSHIP_CATALOGUE.md").read_text().splitlines():
        if not re.match(r"^\| R\d\d ", line):
            continue
        label, a, b, *_ = table_row(line)
        key, name = label.split(" ", 1)
        parsed = [re.fullmatch(r"([A-Z_]+)(?: [a-z]+)? \(([01]),([1N])\)", end) for end in (a, b)]
        assert all(parsed), (label, a, b)
        relations[key] = name, tuple(match.groups() for match in parsed)

    entities = {}
    current = None
    for line in (ROOT / "ENTITY_CATALOGUE.md").read_text().splitlines():
        if line.startswith("## "):
            current = line[3:]
            entities[current] = {}
        elif current and line.startswith("| ") and not line.startswith(("| Attribute ", "| --- ")):
            names, status, _ = table_row(line)
            for name in names.split("; "):
                entities[current][name] = status
    return entities, relations


def point(p):
    return f"{p[0]:.2f},{p[1]:.2f}"


def text(x, y, value, cls="", anchor="middle"):
    return (
        f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">'
        f'{escape(value)}</text>'
    )


def line(a, b, cls="edge"):
    return f'<polyline class="{cls}" points="{point(a)} {point(b)}"/>'


def rectangle(x, y, w, h, cls):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="{cls}"/>'


def ellipse(x, y, rx, ry, cls):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" class="{cls}"/>'


def entity_name(name):
    return LABELS.get(name, name)


def entity_shape(name, coord):
    x, y = coord
    w, h = ENTITY_SIZE
    result = rectangle(x - w / 2, y - h / 2, w, h, "entity")
    if name in WEAK_OWNERS:
        result += rectangle(x - w / 2 + 5, y - h / 2 + 5, w - 10, h - 10, "inner")
    label = entity_name(name)
    if len(label) > 17:
        words = label.split(" ")
        result += text(x, y - 2, words[0], "entity-name")
        result += text(x, y + 13, " ".join(words[1:]), "entity-name")
    else:
        result += text(x, y + 5, label, "entity-name")
    return result


def shape_boundary(center, target, half, diamond=False):
    dx, dy = target[0] - center[0], target[1] - center[1]
    x, y = abs(dx) / half[0], abs(dy) / half[1]
    scale = 1 / (x + y if diamond else max(x, y))
    return center[0] + scale * dx, center[1] + scale * dy


def diamond_shape(name, coord, relation, ratio):
    x, y = coord
    w, h = DIAMOND_SIZE
    result = ""
    for inset in (0, 6) if relation in WEAK_OWNERS.values() else (0,):
        rx, ry = w / 2 - inset, h / 2 - inset / 1.6
        vertices = [(x - rx, y), (x, y - ry), (x + rx, y), (x, y + ry)]
        klass = "diamond" if not inset else "inner"
        result += f'<polygon class="{klass}" points="{" ".join(map(point, vertices))}"/>'
    result += text(x, y - 2, name, "relation-name")
    return result + text(x, y + 14, f"{relation} · {ratio}", "relation-id")


def relation_end(rel, index, coord, node, bounds, offset, use_ports, role):
    rect_half = tuple(value / 2 for value in ENTITY_SIZE)
    diamond_half = tuple(value / 2 for value in DIAMOND_SIZE)
    default = shape_boundary(node, coord, rect_half)
    start = PORTS.get((rel, index), default) if use_ports else default
    finish = shape_boundary(coord, start, diamond_half, diamond=True)
    dx, dy = finish[0] - start[0], finish[1] - start[1]
    length = hypot(dx, dy)
    assert length > 5, (rel, index, start, finish)
    normal = (-dy / length, dx / length)
    lines = ""
    for distance in (-2.5, 2.5) if bounds[0] == "1" else (0,):
        # Extend each parallel stroke slightly into the opaque endpoint shapes.
        ux, uy = dx / length, dy / length
        a = (start[0] + normal[0] * distance - ux * 4, start[1] + normal[1] * distance - uy * 4)
        b = (finish[0] + normal[0] * distance + ux * 4, finish[1] + normal[1] * distance + uy * 4)
        lines += line(a, b)
    anchor = (start[0] + dx * .46, start[1] + dy * .46)
    ox, oy = offset if isinstance(offset, tuple) else (normal[0] * offset, normal[1] * offset)
    label = f"({bounds[0]},{bounds[1]})"
    if role:
        label = f"{label} {role}"
    return lines, text(round(anchor[0] + ox, 1), round(anchor[1] + oy + 4, 1), label, "cardinality")


def header(title, subtitle):
    return (text(28, 35, title, "panel-title", "start") +
            text(28, 57, subtitle, "subtitle", "start"))


def render_panel(key, model):
    title, subtitle, nodes, edges = PANELS[key]
    layers = [header(title, subtitle), "", "", ""]
    for rid, (centre, offset_a, offset_b) in edges.items():
        name, ends = model[rid]
        ratio = "1:N" if any(bound == "N" for _, _, bound in ends) else "1:1"
        for index, (end, offset) in enumerate(zip(ends, (offset_a, offset_b))):
            entity, lo, hi = end
            role = ("old", "new")[index] if rid == "R06" else ""
            lines, label = relation_end(rid, index, centre, nodes[entity], (lo, hi), offset,
                                        key != "report-overview", role)
            layers[1] += lines
            layers[3] += label
        layers[2] += diamond_shape(name, centre, rid, ratio)
    layers[2] += "".join(entity_shape(name, coords) for name, coords in nodes.items())
    if key == "complaints-and-history":
        layers[3] += text(30, 467, "CC-19  R18 and R19 are optional and mutually exclusive.", "note", "start")
        layers[3] += text(30, 485, "Any linked bill or meter must belong to the subject consumer.", "subtitle", "start")
    if key == "payments-and-audit":
        layers[3] += text(65, 334, "CC-17  A committed retry has one initiating account and token.", "note", "start")
        layers[3] += text(65, 357, "CC-22  The audit target descriptor still identifies a deleted target.", "note", "start")
    if key == "report-overview":
        layers[3] += text(28, 505, "(min,max) by entity · double line = total · double rectangle/diamond = weak/identifying", "note", "start")
    return "".join(layers)


def render_attributes(name, attributes):
    center = (303, 168)
    left, right = [], []
    composite = next((part for part in COMPOSITES if part in attributes), None)
    skip = {composite, *COMPOSITES.get(composite, ())} if composite else set()
    names = [attr for attr in attributes if attr not in skip]
    left, right = (names[:2], names[2:]) if composite else (names[::2], names[1::2])
    positions = {}
    for x, side in [(115, left), (491, right)]:
        top, spread = (225, 49) if composite and x == 115 else (64, 227)
        for index, attr in enumerate(side):
            y = top + spread * index / (len(side) - 1) if len(side) > 1 else (top + spread / 2)
            positions[attr] = x, y
    if composite:
        first, last = COMPOSITES[composite]
        positions.update({composite: (181, 123), first: (91, 72), last: (91, 177)})

    body = ""
    for attr, location in positions.items():
        parent = composite if composite and attr in COMPOSITES[composite] else None
        if parent or attr == composite:
            body += line(positions[parent] if parent else center, location, "attribute-edge")
        else:
            x, y = location
            direction = -1 if x < center[0] else 1
            radius = max(53, len(attr) * 3.9 + 13)
            port = (center[0] + ENTITY_SIZE[0] / 2 * direction, center[1] + (y - center[1]) * .15)
            body += line(port, (x - radius * direction, y), "attribute-edge")
    body += entity_shape(name, center)
    for attr, (x, y) in positions.items():
        status = attributes[attr]
        radius = max(53, len(attr) * 3.9 + 13)
        shape_cls = "attribute derived" if status.startswith("D") else "attribute"
        body += ellipse(x, y, radius, 17, shape_cls)
        body += text(x, y + 4, attr, "attribute-name")
        if "partial key" in status or (", key" in status and "partial" not in status):
            span = len(attr) * 3.45
            body += line((x - span, y + 7), (x + span, y + 7),
                         "partial-key" if "partial key" in status else "key")
    label = "Weak · " + WEAK_OWNERS[name] if name in WEAK_OWNERS else (
        "Strong · supporting security" if name in SUPPORT else "Strong")
    return (rectangle(0, 0, 606, 324, "panel") +
            text(18, 25, entity_name(name), "attribute-title", "start") +
            text(588, 24, label, "relation-id", "end") + body)


STYLE = """
text {font-family: Arial, Helvetica, sans-serif; fill:#14202b}
.title {font-size:42px;font-weight:700}
.panel-title {font-size:25px;font-weight:700}
.attribute-title {font-size:16px;font-weight:700}
.subtitle {font-size:14px}
.section {font-size:25px;font-weight:700}
.entity {fill:#edf3f8;stroke:#233544;stroke-width:1.6}
.diamond,.attribute {fill:#fff;stroke:#233544;stroke-width:1.55}
.inner {fill:none;stroke:#233544;stroke-width:1.3}
.panel {fill:#fff;stroke:#acbac5;stroke-width:1}
.entity-name {font-size:14px;font-weight:700}
.relation-name {font-size:12px;font-weight:700}
.relation-id {font-size:11px}
.edge,.attribute-edge,.key,.partial-key {fill:none;stroke:#233544;stroke-width:1.5}
.attribute-edge {stroke-width:1.15}
.cardinality {font-size:12px;font-weight:700;paint-order:stroke;stroke:white;stroke-width:3px}
.note,.attribute-name {font-size:13px}
.derived {stroke-dasharray:5 3}
.partial-key {stroke-dasharray:2 2}
"""


def group(body, x, y):
    return f'<g transform="translate({x} {y})">\n{body}\n</g>\n'


def save(filename, width, height, title, desc, body):
    contents = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
                f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">\n'
                f'<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>\n'
                f'<style>{STYLE}</style><rect width="100%" height="100%" fill="#fff"/>\n'
                f'{body}\n</svg>\n')
    (HERE / filename).write_text(contents)


def main():
    entities, relations = read_model()
    assert set(rid for key, (_, _, _, panel) in PANELS.items()
               if key != "report-overview" for rid in panel) == set(relations)
    assert set(name for _, _, nodes, _ in PANELS.values() for name in nodes) == set(entities)
    sheets = []
    for key in PANELS:
        body = render_panel(key, relations)
        filename = f"voltledger-chen-{key}.svg"
        save(filename, 810 if key == "report-overview" else WIDTH,
             525 if key == "report-overview" else HEIGHT,
             PANELS[key][0], PANELS[key][1], body)
        if key != "report-overview":
            sheets.append(body)

    width = 2000
    first_attrs = 1235
    rows = (len(entities) + 2) // 3
    height = first_attrs + rows * 341 + 34
    body = text(28, 60, "VoltLedger · Complete Chen ER diagram", "title", "start")
    body += text(28, 92, "13 entities  /  22 relationships  /  Electricity Bill Management System", "subtitle", "start")
    body += text(28, 118, "(min,max) counts participation per entity. Double lines denote total participation. Repeated entity names refer to the same type.", "note", "start")
    for index, sheet in enumerate(sheets):
        body += group(rectangle(0, 0, WIDTH, HEIGHT, "panel") + sheet,
                      24 + (index % 2) * 991, 145 + (index // 2) * 517)
    body += text(28, 1195, "Entity attributes", "section", "start")
    body += text(28, 1218, "Solid underline = conceptual key · dashed underline = weak partial key · dashed ellipse = derived · branching ellipses = composite", "note", "start")
    for index, (name, attrs) in enumerate(entities.items()):
        body += group(render_attributes(name, attrs), 24 + (index % 3) * 653,
                      first_attrs + (index // 3) * 341)
    save("voltledger-chen-complete.svg", width, height, "VoltLedger complete Chen ER diagram",
         "Coordinated Chen panels show twenty-two relationships and all attributes of thirteen entity types.",
         body)


if __name__ == "__main__":
    main()
