#!/usr/bin/env python3
"""Build and check the faculty draw.io diagrams against the M2/M3 registers."""

import argparse
from collections import Counter
from math import hypot
from pathlib import Path
import re
import runpy
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
CHEN = runpy.run_path(str(HERE.parent / "render_chen.py"))
REL = runpy.run_path(str(HERE.parent / "render_relational.py"))
ENTITIES, RELATIONSHIPS = CHEN["read_model"]()
DICTIONARY, FKS = REL["read_dictionary"](), REL["read_fks"]()
ALTERNATE_KEYS = REL["read_alternate_keys"]()
MAPPING = dict(re.findall(r"^\| ([A-Z_]+) → ([a-z_]+) \|",
                         (HERE.parents[1] / "RELATIONAL_MAPPING.md").read_text(), re.M))
WEAK = CHEN["WEAK_OWNERS"]
ENTITY_SIZE, DIAMOND_SIZE = CHEN["ENTITY_SIZE"], CHEN["DIAMOND_SIZE"]
ATTRIBUTE_PAGES = (
    ("Identity and metering", ("CONSUMER", "USER_ACCOUNT", "ENROLLMENT_INVITATION", "METER", "METER_READING")),
    ("Tariffs and billing", ("TARIFF_VERSION", "TARIFF_SLAB", "BILL", "BILL_ITEM")),
    ("Payments, complaints and audit", ("PAYMENT", "COMPLAINT", "COMPLAINT_EVENT", "AUDIT_EVENT")),
)
ROLES = {("R06", 0): "predecessor", ("R06", 1): "successor",
         ("R09", 0): "opening", ("R10", 0): "closing"}
INK, MUTED, STROKE = "#142435", "#465f74", "#2c475d"
BORDER, PALE, PAPER = "#b6c6d4", "#eaf1f7", "#ffffff"
CHEN_FILE = HERE / "VoltLedger_Chen_ER.drawio"
REL_FILE = HERE / "VoltLedger_Relational_Schema.drawio"


def number(value):
    return f"{value:.4f}".rstrip("0").rstrip(".")


def box_at(center, size):
    x, y = center
    w, h = size
    return x - w / 2, y - h / 2, w, h


def position(point, center, size):
    x, y, w, h = box_at(center, size)
    return (point[0] - x) / w, (point[1] - y) / h


def line_boundary(point, direction, center, size, *, diamond=False, entering=False):
    """Intersect a participation stroke with the actual rectangle or diamond."""
    axes = ((-1, -1), (-1, 1), (1, -1), (1, 1)) if diamond else ((-1, 0), (1, 0), (0, -1), (0, 1))
    px, py = (2 * (coord - middle) / dim for coord, middle, dim in zip(point, center, size))
    dx, dy = (2 * component / dim for component, dim in zip(direction, size))
    limits = []
    for ax, ay in axes:
        gradient = ax * dx + ay * dy
        if (gradient < -1e-8 if entering else gradient > 1e-8):
            limits.append((1 - ax * px - ay * py) / gradient)
    travel = max(limits) if entering else min(limits)
    return tuple(coord + travel * step for coord, step in zip(point, direction))


class Page:
    def __init__(self, document, name, width, height):
        self.prefix = f"p{len(document) + 1}"
        self.diagram = ET.SubElement(document, "diagram", id=self.prefix, name=name)
        model = ET.SubElement(self.diagram, "mxGraphModel", dx="1200", dy="800", grid="0",
                              gridSize="10", guides="1", tooltips="1", connect="1", arrows="1",
                              fold="1", page="1", pageScale="1", pageWidth=str(width),
                              pageHeight=str(height), background=PAPER, math="0", shadow="0")
        self.root = ET.SubElement(model, "root")
        ET.SubElement(self.root, "mxCell", id="0")
        ET.SubElement(self.root, "mxCell", id="1", parent="0")

    def oid(self, key):
        return f"{self.prefix}-{key}"

    def shape(self, key, bounds, value="", *, kind="rectangle", fill=PAPER, stroke=STROKE,
              width="1.5", size=14, font_style=0, color=INK, align="center", spacing=0,
              parent=None, extra=""):
        cell_id = self.oid(key)
        shape_style = "group;" if kind == "group" else f"shape={kind};"
        style = (f"{shape_style}rounded=0;whiteSpace=wrap;html=0;fillColor={fill};"
                 f"strokeColor={stroke};strokeWidth={width};fontFamily=Arial;fontSize={size};"
                 f"fontColor={color};fontStyle={font_style};align={align};verticalAlign=middle;"
                 f"spacing=0;spacingLeft={spacing};spacingRight={spacing};{extra}")
        cell = ET.SubElement(self.root, "mxCell", id=cell_id, value=value, style=style,
                             vertex="1", parent=parent or "1")
        coords = dict(zip(("x", "y", "width", "height"), map(number, bounds)))
        ET.SubElement(cell, "mxGeometry", coords, **{"as": "geometry"})
        return cell_id

    def label(self, key, bounds, value, *, size=14, bold=False, align="left", color=INK,
              parent=None):
        return self.shape(key, bounds, value, kind="label", fill="none", stroke="none",
                          size=size, font_style=int(bold), color=color, align=align, parent=parent,
                          extra="connectable=0;")

    def edge(self, key, source, target, *, ports=None, arrow=False, dashed=False, width="1.5"):
        style = (f"edgeStyle=none;rounded=0;html=0;startArrow=none;strokeColor={STROKE};"
                 f"strokeWidth={width};endArrow={'block' if arrow else 'none'};endSize=8;")
        if dashed:
            style += "dashed=1;dashPattern=5 4;"
        if ports:
            for end, (x, y) in zip(("exit", "entry"), ports):
                style += f"{end}X={number(x)};{end}Y={number(y)};{end}Perimeter=0;"
        cell = ET.SubElement(self.root, "mxCell", id=self.oid(key), edge="1", parent="1",
                             source=source, target=target, style=style)
        ET.SubElement(cell, "mxGeometry", relative="1", **{"as": "geometry"})

    def heading(self, title, subtitle, width, height):
        self.shape("paper", (0, 0, width, height), stroke="none", extra="locked=1;connectable=0;")
        self.label("heading", (28, 21, width - 56, 42), title, size=34, bold=True)
        self.label("subtitle", (30, 67, width - 60, 22), subtitle, size=16, color=MUTED)


def chen_entity(page, key, entity, center):
    label = CHEN["entity_name"](entity)
    if len(label) > 17:
        label = label.replace(" ", "\n", 1)
    node = page.shape(key, box_at(center, ENTITY_SIZE), label, fill=PALE, size=14, font_style=1)
    if entity in WEAK:
        w, h = ENTITY_SIZE
        page.shape(f"{key}-inner", (5, 5, w - 10, h - 10), fill="none", width="1.15",
                   parent=node, extra="connectable=0;")
    return node


def chen_diamond(page, rid, center, name, ends):
    w, h = DIAMOND_SIZE
    diamond = page.shape(f"rel-{rid}", box_at(center, DIAMOND_SIZE), kind="rhombus",
                         extra="perimeter=rhombusPerimeter;")
    if rid in WEAK.values():
        page.shape(f"rel-{rid}-inner", (6, 4, w - 12, h - 8), kind="rhombus", fill="none",
                   width="1.15", parent=diamond, extra="connectable=0;")
    page.label(f"name-{rid}", (6, 23, w - 12, 17), name, size=12, bold=True,
               align="center", parent=diamond)
    ratio = "1:N" if any(end[2] == "N" for end in ends) else "1:1"
    page.label(f"ratio-{rid}", (9, 39, w - 18, 14), f"{rid} · {ratio}", size=10,
               color=MUTED, align="center", parent=diamond)
    return diamond


def chen_leg(page, rid, index, bounds, source, target, node, diamond, offset, origin):
    rect_half = [value / 2 for value in ENTITY_SIZE]
    diamond_half = [value / 2 for value in DIAMOND_SIZE]
    boundary = CHEN["shape_boundary"]
    start = CHEN["PORTS"].get((rid, index), boundary(node, diamond, rect_half))
    finish = boundary(diamond, start, diamond_half, diamond=True)
    dx, dy = finish[0] - start[0], finish[1] - start[1]
    length = hypot(dx, dy)
    nx, ny = -dy / length, dx / length
    lo, hi = bounds
    strokes = (-2.5, 2.5) if lo == "1" else (0,)
    for line, shift in enumerate(strokes):
        a = start[0] + nx * shift, start[1] + ny * shift
        b = finish[0] + nx * shift, finish[1] + ny * shift
        a = line_boundary(a, (dx, dy), node, ENTITY_SIZE)
        b = line_boundary(b, (dx, dy), diamond, DIAMOND_SIZE, diamond=True, entering=True)
        page.edge(f"leg-{rid}-{index}-{line}", source, target,
                  ports=(position(a, node, ENTITY_SIZE), position(b, diamond, DIAMOND_SIZE)))
    ox, oy = offset if isinstance(offset, tuple) else (nx * offset, ny * offset)
    x = origin[0] + start[0] + dx * .46 + ox
    y = origin[1] + start[1] + dy * .46 + oy
    role = ROLES.get((rid, index))
    adjustments = {("R04", 0): (0, 11), ("R06", 0): (-6, -8), ("R06", 1): (-8, 13),
                   ("R09", 0): (-30, -4), ("R10", 0): (10, 7), ("R16", 0): (-4, 0)}
    adjust_x, adjust_y = adjustments.get((rid, index), (0, 0))
    x, y = x + adjust_x, y + adjust_y
    label = f"({lo},{hi})" + (f" {role}" if role else "")
    return f"end-{rid}-{index}", (x - 57, y - 8, 114, 16), label


def chen_overview(document):
    page = Page(document, "Complete relationship overview", 1988, 1198)
    page.heading("VoltLedger | Chen ER relationship overview",
                 "13 entity types · 22 relationships · repeated entity names represent the same type.", 1988, 1198)
    page.label("legend-participation", (30, 93, 1928, 22),
               "(min,max) is per named entity end · single line = partial participation · double line = total participation · double rectangle = weak entity · double diamond = identifying relationship.",
               size=15, color=MUTED)
    for index, (key, (title, subtitle, nodes, edges)) in enumerate(CHEN["PANELS"].items()):
        if key == "report-overview":
            continue
        px, py = 28 + index % 2 * 970, 128 + index // 2 * 518
        page.shape(f"panel-{index}", (px, py, 960, 505), stroke=BORDER, width="1",
                   extra="locked=1;connectable=0;")
        page.label(f"panel-title-{index}", (px + 20, py + 12, 920, 28), title, size=23, bold=True)
        page.label(f"panel-note-{index}", (px + 21, py + 42, 915, 21), subtitle, color=MUTED)
        cells = {entity: chen_entity(page, f"overview-{index}-{entity}", entity, (px + x, py + y))
                 for entity, (x, y) in nodes.items()}
        labels = []
        for rid, (center, *offsets) in edges.items():
            name, ends = RELATIONSHIPS[rid]
            target = chen_diamond(page, rid, (px + center[0], py + center[1]), name, ends)
            for end, ((entity, lo, hi), offset) in enumerate(zip(ends, offsets)):
                labels.append(chen_leg(page, rid, end, (lo, hi), cells[entity], target,
                                       nodes[entity], center, offset, (px, py)))
        for label_id, bounds, value in labels:
            page.label(label_id, bounds, value, size=12, bold=True, align="center")
        if key == "complaints-and-history":
            page.label("complaint-context", (px + 26, py + 463, 900, 23),
                       "R18 and R19 are optional and mutually exclusive. Any linked bill or meter belongs to the subject consumer.",
                       size=13, color=MUTED)
        if key == "payments-and-audit":
            page.label("historical-audit-target", (px + 27, py + 359, 660, 23),
                       "Audit target descriptors survive target deletion.", size=13, color=MUTED)


def attribute_positions(attributes):
    composites = CHEN["COMPOSITES"]
    composite = next((attr for attr in composites if attr in attributes), None)
    components = composites.get(composite, ())
    names = [attr for attr in attributes if attr != composite and attr not in components]
    left, right = (names[:2], names[2:]) if composite else (names[::2], names[1::2])
    positions = {}
    for x, side in ((115, left), (491, right)):
        start, span = (232, 52) if composite and x == 115 else (65, 221)
        for index, attribute in enumerate(side):
            y = start + span * (index / (len(side) - 1) if len(side) > 1 else .5)
            positions[attribute] = (x, y)
    if composite:
        first, last = components
        positions.update({composite: (181, 123), first: (91, 72), last: (91, 177)})
    return positions, composite, components


def slug(value):
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def primary_columns(table):
    return [column for column, _, _, key in DICTIONARY[table] if "PK" in key]


def logical_pk(entity):
    table = MAPPING[entity]
    columns = primary_columns(table)
    key = columns[0] if len(columns) == 1 else f"({', '.join(columns)})"
    return f"Logical primary key  {table}.{key}"


def chen_attribute_card(page, entity, px, py):
    page.shape(f"card-{entity}", (px, py, 606, 349), stroke=BORDER, width="1",
               extra="locked=1;connectable=0;")
    page.label(f"card-title-{entity}", (px + 16, py + 10, 350, 26), CHEN["entity_name"](entity),
               size=16, bold=True)
    identity = f"Weak · identified through {WEAK[entity]}" if entity in WEAK else "Strong entity"
    page.label(f"classification-{entity}", (px + 350, py + 10, 239, 26), identity,
               size=13, color=MUTED, align="right")
    page.label(f"logical-pk-{entity}", (px + 16, py + 316, 574, 21), logical_pk(entity), size=13, color=MUTED)
    center = (px + 303, py + 168)
    node = chen_entity(page, f"entity-{entity}", entity, center)
    attributes = ENTITIES[entity]
    positions, composite, components = attribute_positions(attributes)
    cells = {}
    for attribute, (x, y) in positions.items():
        status = attributes[attribute]
        key = f"attr-{entity}-{slug(attribute)}"
        rx = max(53, len(attribute) * 3.9 + 13)
        extra = "perimeter=ellipsePerimeter;"
        if status.startswith("D"):
            extra += "dashed=1;dashPattern=5 3;"
        if "partial key" in status:
            extra += "spacingBottom=3;"
        cells[attribute] = page.shape(key, box_at((px + x, py + y), (2 * rx, 34)), attribute,
                                      kind="ellipse", size=13, font_style=4 if ", key" in status else 0,
                                      extra=extra)
        if "partial key" in status:
            half = len(attribute) * 3.2
            page.shape(f"{key}-underline", (rx - half, 23, 2 * half, 1), kind="line",
                       width="1", fill="none", parent=cells[attribute],
                       extra="dashed=1;dashPattern=2 2;connectable=0;")
    for attribute, (x, y) in positions.items():
        key = f"attr-edge-{entity}-{slug(attribute)}"
        if attribute in components:
            page.edge(key, cells[composite], cells[attribute], width="1.15")
        elif attribute == composite:
            page.edge(key, node, cells[attribute], width="1.15")
        else:
            left = x < 303
            ports = ((0 if left else 1, .5 + (y - 168) * .15 / ENTITY_SIZE[1]), (1 if left else 0, .5))
            page.edge(key, node, cells[attribute], ports=ports, width="1.15")


def chen_document():
    document = ET.Element("mxfile", host="Electron", version="32.8.0")
    chen_overview(document)
    for title, names in ATTRIBUTE_PAGES:
        width, height = 1288, 151 + ((len(names) + 1) // 2) * 366
        page = Page(document, f"Attributes · {title}", width, height)
        page.heading(f"Chen attributes | {title}",
                     "Conceptual identifiers and attributes. All 22 relationship paths appear on the overview page.",
                     width, height)
        page.label("legend-attributes", (30, 95, width - 60, 22),
                   "Solid underline = entity key · dashed underline = weak partial key · dashed ellipse = derived · branching ellipses = composite.",
                   color=MUTED, size=15)
        for index, entity in enumerate(names):
            chen_attribute_card(page, entity, 28 + index % 2 * 625, 133 + index // 2 * 366)
    return document


def column_flags(table, column, nullability, key):
    flags = [tag for tag in ("PK", "FK") if tag in key]
    flags += [f"AK{index}" for index, fields in enumerate(ALTERNATE_KEYS[table], 1) if column in fields]
    if "scoped" in key:
        flags.append("sUQ")
    if nullability.startswith("N/"):
        flags.append("NULL")
    return " · ".join(flags)


def relational_fk(page, fid, source, y):
    _, _, parent, key, optional = FKS[fid]
    target = page.shape(f"target-{fid}-{parent}-{key}", (746, y + 3, 343, 28), f"{parent}.{key}",
                        stroke=BORDER, width="1", align="left", spacing=12, size=15, fill=PALE)
    page.label(f"target-key-{fid}", (299, 0, 30, 28), "PK", size=11, bold=True,
               color=MUTED, align="right", parent=target)
    page.edge(f"fk-{fid}", source, target, arrow=True, dashed=optional, ports=((1, .5), (0, .5)))
    parent_count = "0..1" if optional else "1"
    child_count = "0..1" if fid in REL["FK_UNIQUE"] else "0..N"
    page.label(f"fk-parent-count-{fid}", (537, y, 202, 15),
               f"{fid} · {parent_count} parent per child", size=11, bold=True, color=MUTED, align="center")
    page.label(f"fk-child-count-{fid}", (537, y + 18, 202, 15),
               f"{child_count} children per parent", size=11, color=MUTED, align="center")


def relational_document():
    document = ET.Element("mxfile", host="Electron", version="32.8.0")
    width, row_height = 1117, 34
    lookup = {(item[0], item[1]): fid for fid, item in FKS.items()}
    footnotes = {
        "identity-and-metering": "F06: a commissioned meter requires a baseline. F05 models predecessor and successor within meters.",
        "billing-and-tariffs": "F09 and F10 point to independently pinned opening and closing readings. F12: each issued bill requires bill items.",
        "payments-complaints-audit": "Exactly one of F16–F18 supplies the complaint subject path. F19: creation includes an initial OPEN event.",
    }
    for section, (title, names) in REL["GROUPS"].items():
        height = 231 + sum(56 + row_height * len(DICTIONARY[table]) for table in names)
        page = Page(document, title, width, height)
        page.heading(f"Relational schema | {title}",
                     "Verified physical schema · MySQL 8.4.13 / InnoDB · 13 relations and 21 FK paths across three pages.",
                     width, height)
        page.label("key-legend", (30, 93, 1060, 21),
                   "PK primary key · FK foreign key · AK alternate key · repeated AK number = one composite AK · sUQ scoped unique · NULL nullable.",
                   color=MUTED, size=14)
        page.label("type-legend", (30, 115, 1060, 21),
                   "ID = BIGINT UNSIGNED · B = utf8mb4_0900_bin · UTC = timestamp supplied in UTC. Dashed arrows indicate nullable FKs.",
                   color=MUTED, size=14)
        page.label("source-heading", (28, 148, 504, 26), "Relations and columns", size=18, bold=True)
        page.label("target-heading", (746, 148, 343, 26), "Referenced primary-key rows", size=18, bold=True)
        y = 182
        for table in names:
            rows = DICTIONARY[table]
            primary = primary_columns(table)
            group = page.shape(f"table-group-{table}", (28, y, 504, 36 + len(rows) * row_height),
                               kind="group", fill="none", stroke="none",
                               extra="container=1;recursiveResize=0;collapsible=0;connectable=0;")
            page.shape(f"table-{table}", (0, 0, 504, 36), table, parent=group,
                       stroke=BORDER, width="1", fill=PALE, size=17, font_style=1,
                       align="left", spacing=12, extra="connectable=0;")
            if len(primary) > 1:
                page.label(f"composite-{table}", (208, 0, 285, 36), f"Composite PK ({', '.join(primary)})",
                           parent=group, align="right", size=13, color=MUTED)
            for index, (column, type_name, nullable, key) in enumerate(rows):
                row_y = 36 + index * row_height
                cell = page.shape(f"column-{table}-{column}", (0, row_y, 504, row_height), column, parent=group,
                                  fill=PAPER if index % 2 == 0 else "#f6f9fb", stroke=BORDER,
                                  width="0.75", align="left", spacing=149, size=15)
                page.label(f"flags-{table}-{column}", (12, 0, 126, row_height),
                           column_flags(table, column, nullable, key), size=11, bold=True, color=MUTED,
                           parent=cell)
                page.label(f"type-{table}-{column}", (348, 0, 144, row_height), type_name, size=13,
                           align="right", color=MUTED, parent=cell)
                if (table, column) in lookup:
                    relational_fk(page, lookup[table, column], cell, y + row_y)
            y += 56 + len(rows) * row_height
        page.label("participation-note", (28, y + 2, 1060, 24), footnotes[section], size=14, color=MUTED)
    return document


def write(document, path):
    ET.indent(document, space="  ")
    ET.ElementTree(document).write(path, encoding="utf-8", xml_declaration=True)


def require(condition, description):
    if not condition:
        raise ValueError(description)


def load_pages(path, page_names):
    document = ET.parse(path).getroot()
    require(document.tag == "mxfile", f"{path.name}: expected native mxfile")
    require([page.get("name") for page in document] == list(page_names), f"{path.name}: page order or titles")
    document_ids = set()
    pages = []
    for diagram in document:
        model = diagram.find("mxGraphModel")
        require(diagram.tag == "diagram" and model is not None, f"{path.name}: missing mxGraphModel")
        root = model.find("root")
        require(root is not None and root[0].attrib == {"id": "0"} and root[1].attrib == {"id": "1", "parent": "0"},
                f"{path.name}: invalid graph root/layer")
        cells = {cell.get("id"): cell for cell in root}
        require(len(cells) == len(root), f"{path.name}: duplicate object ID")
        prefix = f"{diagram.get('id')}-"
        for cell_id, cell in list(cells.items())[2:]:
            geometry = cell.find("mxGeometry")
            style = cell.get("style", "")
            require(cell_id.startswith(prefix) and cell_id not in document_ids, f"{path.name}: duplicate or invalid ID {cell_id}")
            document_ids.add(cell_id)
            require(cell.tag == "mxCell" and cell.get("parent") in cells and cell.get("parent") != cell_id
                    and geometry is not None and geometry.get("as") == "geometry"
                    and "shape=image" not in style and "image=" not in style,
                    f"{path.name}: invalid native object {cell_id}")
            is_edge, is_vertex = cell.get("edge") == "1", cell.get("vertex") == "1"
            require(is_edge != is_vertex, f"{path.name}: object is neither a vertex nor an edge: {cell_id}")
            if is_edge:
                require(all(ref in cells and cells[ref].get("vertex") == "1"
                            for ref in (cell.get("source"), cell.get("target"))),
                        f"{path.name}: dangling connector {cell_id}")
            else:
                require(all(float(geometry.get(dim, 0)) > 0 for dim in ("width", "height")),
                        f"{path.name}: empty shape {cell_id}")
        pages.append({cell_id.removeprefix(prefix): cell for cell_id, cell in list(cells.items())[2:]})
    return pages


def validate_chen():
    page_names = ["Complete relationship overview", *(f"Attributes · {title}" for title, _ in ATTRIBUTE_PAGES)]
    overview, *sheets = load_pages(CHEN_FILE, page_names)
    overview_entities = {key.split("-", 2)[2] for key in overview
                         if re.fullmatch(r"overview-\d+-[A-Z_]+", key)}
    require(overview_entities == set(ENTITIES), "Chen overview entity coverage")
    for key, cell in overview.items():
        if re.fullmatch(r"overview-\d+-[A-Z_]+", key):
            entity = key.split("-", 2)[2]
            require(cell.get("value").replace("\n", " ") == CHEN["entity_name"](entity)
                    and "shape=rectangle;" in cell.get("style"), f"Chen overview entity label/shape {entity}")
            require((f"{key}-inner" in overview) == (entity in WEAK), f"Chen weak rectangle {entity}")
    require({key[4:] for key in overview if re.fullmatch(r"rel-R\d{2}", key)} == set(RELATIONSHIPS),
            "Chen relationship coverage")
    expected_ends = set()
    for rid, (name, ends) in RELATIONSHIPS.items():
        diamond = overview[f"rel-{rid}"]
        require("shape=rhombus;" in diamond.get("style") and overview[f"name-{rid}"].get("value") == name,
                f"Chen relationship shape/name {rid}")
        require((f"rel-{rid}-inner" in overview) == (rid in WEAK.values()), f"Chen identifying diamond {rid}")
        for index, (entity, lo, hi) in enumerate(ends):
            label_key = f"end-{rid}-{index}"
            expected_ends.add(label_key)
            role = ROLES.get((rid, index))
            require(overview[label_key].get("value") == f"({lo},{hi})" + (f" {role}" if role else ""),
                    f"Chen cardinality or role {rid} end {index}")
            lines = [cell for key, cell in overview.items() if key.startswith(f"leg-{rid}-{index}-")]
            require(len(lines) == int(lo) + 1 and len({line.get("style") for line in lines}) == len(lines),
                    f"Chen participation strokes {rid} end {index}")
            for line in lines:
                require(re.fullmatch(rf"p1-overview-\d+-{entity}", line.get("source"))
                        and line.get("target") == diamond.get("id"), f"Chen relationship terminals {rid} end {index}")
    require({key for key in overview if key.startswith("end-")} == expected_ends, "Chen unexpected ends")
    coverage = Counter()
    attribute_count = 0
    for sheet, (_, names) in zip(sheets, ATTRIBUTE_PAGES):
        require({key[7:] for key in sheet if re.fullmatch(r"entity-[A-Z_]+", key)} == set(names),
                "Chen attribute sheet entity coverage")
        for name in names:
            coverage[name] += 1
            entity = sheet[f"entity-{name}"]
            require(entity.get("value").replace("\n", " ") == CHEN["entity_name"](name)
                    and (f"entity-{name}-inner" in sheet) == (name in WEAK), f"Chen attribute entity {name}")
            require(sheet[f"logical-pk-{name}"].get("value") == logical_pk(name), f"Chen logical PK crosswalk {name}")
            attr_prefix = f"attr-{name}-"
            actual = {cell.get("value"): cell for key, cell in sheet.items()
                      if key.startswith(attr_prefix) and not key.endswith("-underline")}
            expected = ENTITIES[name]
            require(set(actual) == set(expected), f"Chen attributes for {name}")
            attribute_count += len(actual)
            for attribute, status in expected.items():
                cell = actual[attribute]
                key = f"{attr_prefix}{slug(attribute)}"
                style = cell.get("style")
                underline = sheet.get(f"{key}-underline")
                require("shape=ellipse;" in style and ("dashed=1;" in style) == status.startswith("D")
                        and ("fontStyle=4;" in style) == (", key" in status)
                        and (underline is not None) == ("partial key" in status), f"Chen attribute notation {name}.{attribute}")
                if underline is not None:
                    require("shape=line;" in underline.get("style") and "dashed=1;" in underline.get("style")
                            and underline.get("parent") == cell.get("id"), f"Chen dashed underline {name}.{attribute}")
                parent = next((group for group, parts in CHEN["COMPOSITES"].items()
                               if attribute in parts and group in expected), None)
                edge = sheet[f"attr-edge-{name}-{slug(attribute)}"]
                require(edge.get("target") == cell.get("id")
                        and edge.get("source") == (actual[parent] if parent else entity).get("id"),
                        f"Chen attribute connector {name}.{attribute}")
    require(coverage == Counter(ENTITIES.keys()), "Chen entity attribute sheets must cover each entity exactly once")
    require((len(coverage), len(RELATIONSHIPS), len(expected_ends), len(WEAK)) == (13, 22, 44, 4),
            "Chen approved counts")
    print(f"Chen: 4 pages, 13 entity types (9 strong, 4 weak), {attribute_count} attributes, "
          "22 relationships (4 identifying), 44 endpoints; R06/R09/R10 roles verified.")


def validate_relational():
    groups = list(REL["GROUPS"].values())
    pages = load_pages(REL_FILE, [label for label, _ in groups])
    tables, columns, arrows = Counter(), Counter(), Counter()
    for sheet, (_, names) in zip(pages, groups):
        require({key[12:] for key in sheet if key.startswith("table-group-")} == set(names), "Relational page table coverage")
        expected_columns = {f"column-{table}-{column}" for table in names for column, *_ in DICTIONARY[table]}
        require({key for key in sheet if key.startswith("column-")} == expected_columns, "Relational page column coverage")
        for table in names:
            tables[table] += 1
            group_id = sheet[f"table-group-{table}"].get("id")
            require(sheet[f"table-{table}"].get("value") == table
                    and sheet[f"table-{table}"].get("parent") == group_id, f"Relational table title {table}")
            primary = []
            for column, type_name, nullable, key in DICTIONARY[table]:
                columns[table, column] += 1
                if "PK" in key:
                    primary.append(column)
                row = sheet[f"column-{table}-{column}"]
                type_label = sheet[f"type-{table}-{column}"]
                flags_label = sheet[f"flags-{table}-{column}"]
                require(row.get("value") == column and row.get("parent") == group_id and type_label.get("value") == type_name
                        and flags_label.get("value") == column_flags(table, column, nullable, key)
                        and type_label.get("parent") == flags_label.get("parent") == row.get("id"),
                        f"Relational column, type or key flags {table}.{column}")
            if len(primary) > 1:
                require(sheet[f"composite-{table}"].get("value") == f"Composite PK ({', '.join(primary)})",
                        f"Relational composite primary key {table}")
        expected_fks = {fid for fid, entry in FKS.items() if entry[0] in names}
        require({key[3:] for key, cell in sheet.items() if key.startswith("fk-") and cell.get("edge") == "1"}
                == expected_fks, "Relational page foreign-key coverage")
        for fid in expected_fks:
            arrows[fid] += 1
            child, column, parent, referenced, nullable = FKS[fid]
            edge = sheet[f"fk-{fid}"]
            target = sheet[f"target-{fid}-{parent}-{referenced}"]
            require(edge.get("source") == sheet[f"column-{child}-{column}"].get("id")
                    and edge.get("target") == target.get("id") and target.get("value") == f"{parent}.{referenced}"
                    and any(field == referenced and "PK" in key for field, _, _, key in DICTIONARY[parent])
                    and sheet[f"target-key-{fid}"].get("value") == "PK"
                    and "endArrow=block;" in edge.get("style") and ("dashed=1;" in edge.get("style")) == nullable,
                    f"Relational FK-to-PK connector {fid}")
    require(tables == Counter(DICTIONARY.keys()) and arrows == Counter(FKS.keys())
            and (len(tables), len(columns), len(arrows)) == (13, 88, 21), "Relational approved counts")
    print("Relational: 3 pages, 13 relations, 88 approved columns, 21 FK-to-PK connectors; types, keys and nullable paths verified.")


def validate():
    validate_chen()
    validate_relational()
    print("Both sources: native mxGraphModel XML, unique object IDs and valid editable connector terminals.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check existing sources without regenerating")
    args = parser.parse_args()
    if not args.check:
        write(chen_document(), CHEN_FILE)
        write(relational_document(), REL_FILE)
    validate()


if __name__ == "__main__":
    main()
