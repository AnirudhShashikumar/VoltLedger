"""Render separate logical schema SVGs from the M3 dictionary and FK register."""
from html import escape
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
DB = HERE.parent
NS = "http://www.w3.org/2000/svg"
FK_UNIQUE = {"F01", "F05", "F09", "F10"}
CHILD_MIN = {"F06": "commissioned needs a baseline",
             "F12": "issued bill needs lines",
             "F19": "case needs OPEN at creation"}

GROUPS = {
    "identity-and-metering": (
        "Identity and metering",
        ("consumers", "user_accounts", "enrollment_invitations", "meters", "meter_readings"),
    ),
    "billing-and-tariffs": (
        "Billing and tariffs",
        ("tariff_versions", "tariff_slabs", "bills", "bill_items"),
    ),
    "payments-complaints-audit": (
        "Payments, complaints and audit",
        ("payments", "complaints", "complaint_events", "audit_events"),
    ),
}

STYLE = """
text {font-family:Arial,Helvetica,sans-serif;fill:#142435}
.title {font-size:32px;font-weight:700}
.section {font-size:21px;font-weight:700}
.sub {font-size:14px}
.label {font-size:13px;font-weight:700}
.fine {font-size:12px}
.field {font-size:14px}
.table {fill:#fff;stroke:#70849c;stroke-width:1}
.head {fill:#e9f0f7}
.line {fill:none;stroke:#27445d;stroke-width:1.6}
.optional {stroke-dasharray:5 3}
.badge {font-size:11px;font-weight:700;fill:#275473}
.rel {fill:#f7f9fc;stroke:#bfccda;stroke-width:1}
"""


def parts(line):
    return [field.strip() for field in line.strip().strip("|").split("|")]


def read_dictionary():
    data = {}
    current = None
    for line in (DB / "DATA_DICTIONARY.md").read_text().splitlines():
        if line.startswith("## "):
            current = line[3:]
            data[current] = []
        elif current and line.startswith("| ") and not line.startswith(("| Column ", "| --- ")):
            name, type_name, nullability, key, _, _ = parts(line)
            data[current].append((name, type_name, nullability, key))
    return data


def read_fks():
    fks = {}
    for line in (DB / "REFERENTIAL_ACTIONS.md").read_text().splitlines():
        if not re.match(r"^\| F\d{2} \|", line):
            continue
        fid, _, child, parent, nullable, *_ = parts(line)
        fks[fid] = (*child.split("."), *parent.split("."), nullable == "N")
    return fks


def read_alternate_keys():
    data = {}
    for line in (DB / "RELATIONAL_SCHEMA.md").read_text().splitlines():
        if not line.startswith("| ") or line.startswith(("| Relation ", "| --- ")):
            continue
        relation, _, alternate, *_ = parts(line)
        data[relation] = [tuple(field.strip() for field in group.strip().strip("()").split(","))
                          for group in alternate.split(";") if group.strip() != "—"]
    return data


def text(x, y, value, cls, anchor="start"):
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{escape(value)}</text>'


def rectangle(x, y, width, height, cls, radius=0):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" class="{cls}" rx="{radius}"/>'


def edge(points, optional=False):
    positions = " ".join(f"{x},{y}" for x, y in points)
    cls = "line optional" if optional else "line"
    return f'<polyline points="{positions}" class="{cls}" marker-end="url(#arrow)"/>'


def save(filename, width, height, heading, summary, body):
    svg = (
        f'<svg xmlns="{NS}" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        'role="img" aria-labelledby="title desc">\n'
        f'<title id="title">{escape(heading)}</title><desc id="desc">{escape(summary)}</desc>\n'
        f'<style>{STYLE}</style>\n'
        '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" '
        'orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#27445d"/></marker></defs>'
        f'<rect width="{width}" height="{height}" fill="#fff"/>\n{body}\n</svg>\n'
    )
    (HERE / filename).write_text(svg)


def relation_card(name, fields, alternate, x, y, width):
    height = 39 + 22 * len(fields)
    body = rectangle(x, y, width, height, "table", 7)
    body += rectangle(x + 1, y + 1, width - 2, 31, "head", 6)
    body += text(x + 12, y + 21, name, "label")
    for index, (field, type_name, nullable, key) in enumerate(fields):
        yrow = y + 51 + 22 * index
        badges = [tag for tag in ("PK", "FK") if tag in key]
        badges.extend(f"AK{i}" for i, fields_in_key in enumerate(alternate, 1) if field in fields_in_key)
        if "scoped" in key:
            badges.append("sUQ")
        if nullable.startswith("N/"):
            badges.append("?")
        body += text(x + 11, yrow, " ".join(badges), "badge")
        body += text(x + 97, yrow, field, "field")
        body += text(x + width - 11, yrow, type_name, "fine", "end")
    return body


def fk_row(fid, details, x, y, width):
    child, column, parent, key, nullable = details
    half = width / 2
    body = rectangle(x, y, width, 62, "rel", 7)
    body += text(x + 12, y + 21, f"{fid}   {child}.{column}", "label")
    body += text(x + width - 12, y + 21, f"{parent}.{key}", "label", "end")
    body += edge([(x + half - 35, y + 31), (x + half + 35, y + 31)], nullable)
    parents = "0..1" if nullable else "1"
    children = "0..1" if fid in FK_UNIQUE else "0..N"
    body += text(x + 12, y + 48, f"{parents} parent per child", "fine")
    qualifier = CHILD_MIN.get(fid)
    if qualifier:
        body += text(x + half, y + 49, qualifier, "fine", "middle")
    body += text(x + width - 12, y + 48, f"{children} children per parent", "fine", "end")
    return body


def render_catalogue(stem, heading, names, fks, data, alternate, complete=False):
    card_width, margin, col_gap = 440, 28, 14
    cols = 3 if complete else 2
    width = cols * card_width + (cols - 1) * col_gap + margin * 2
    summary = ("13 relations and 21 FK arrows. Unconditional keys and scoped uniqueness follow the key register."
               if complete else "Logical relations and their outgoing foreign-key paths.")
    body = text(margin, 54, heading, "title") + text(margin, 84, summary, "sub")
    body += text(margin, 108, "PK primary · shared AK number = composite alternate key · FK foreign · sUQ scoped unique · ? nullable · B binary collation", "sub")
    y = 134
    for start in range(0, len(names), cols):
        row = names[start:start + cols]
        for index, name in enumerate(row):
            body += relation_card(name, data[name], alternate[name],
                                  margin + index * (card_width + col_gap), y, card_width)
        y += max(39 + 22 * len(data[name]) for name in row) + 15

    y += 16
    body += text(margin, y + 19, "Foreign-key paths", "section")
    body += text(margin, y + 42, "Arrow runs from child to parent. Dashed means nullable. All parent targets are primary keys.", "sub")
    y += 58
    edge_cols = 2 if complete else 1
    edge_width = (width - margin * 2 - (edge_cols - 1) * col_gap) // edge_cols
    for index, (fid, details) in enumerate(fks.items()):
        body += fk_row(fid, details, margin + (index % edge_cols) * (edge_width + col_gap),
                       y + (index // edge_cols) * 72, edge_width)
    y += ((len(fks) + edge_cols - 1) // edge_cols) * 72 + 20
    save(f"voltledger-relational-{stem}.svg", width, y, heading, summary, body)


def render_overview(data, fks):
    heading = "VoltLedger · Relational schema overview"
    summary = "Core paths for Fig. 4.2. See the complete diagram for all keys, columns and links."
    body = text(25, 45, heading, "title") + text(25, 72, summary, "sub")
    # Two-column endpoint pairs in reading order make every connector unambiguous at report scale.
    selected = ("F04", "F06", "F08", "F09", "F10", "F11", "F12", "F13", "F14", "F17", "F19")
    for index, fid in enumerate(selected):
        child, column, parent, key, optional = fks[fid]
        y = 115 + index * 48
        body += rectangle(25, y, 313, 34, "table", 5)
        body += rectangle(443, y, 301, 34, "table", 5)
        body += text(37, y + 21, f"{child}.{column}", "label")
        body += text(455, y + 21, f"{parent}.{key}", "label")
        body += edge([(338, y + 17), (443, y + 17)], optional)
        body += text(390, y + 12, fid, "badge", "middle")
        body += text(390, y + 32, "0..1" if optional else "1", "fine", "middle")
    footer_y = 115 + len(selected) * 48 + 12
    body += text(25, footer_y, "Dashed = optional FK. Cardinality under each arrow counts parents per child.", "sub")
    body += text(25, footer_y + 22, "Complaints use exactly one of three subject paths. Both reading references are mandatory.", "sub")
    save("voltledger-relational-overview.svg", 770, footer_y + 49, heading, summary, body)


def main():
    data, fks = read_dictionary(), read_fks()
    alternate = read_alternate_keys()
    assert len(data) == 13 and len(fks) == 21
    assert set(alternate) == set(data)
    assert {name for _, group in GROUPS.values() for name in group} == set(data)
    for child, column, parent, key, _ in fks.values():
        assert column in {field[0] for field in data[child]}
        assert key in {field[0] for field in data[parent]}
    render_catalogue("complete", "VoltLedger · Complete relational schema", tuple(data), fks, data, alternate, True)
    for stem, (heading, names) in GROUPS.items():
        subset = {fid: link for fid, link in fks.items() if link[0] in names}
        render_catalogue(stem, heading, names, subset, data, alternate)
    render_overview(data, fks)


if __name__ == "__main__":
    main()
