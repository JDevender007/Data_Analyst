"""Structural validation of the PBIP semantic model (TMDL) and report (PBIR).

The Power BI Developer Mode project is plain text, so it can be validated
without Power BI Desktop: parse the TMDL files into tables/columns/measures/
relationships, parse the PBIR report into pages/visuals/field bindings, then
cross-check that every report binding resolves to a real model field and that
the layout is inside the canvas without overlaps.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "ExecutiveSales.SemanticModel"
REPORT_DIR = ROOT / "ExecutiveSales.Report"

CANVAS_WIDTH = 1280
CANVAS_HEIGHT = 720


@dataclass
class Column:
    name: str
    data_type: str
    is_key: bool = False
    is_hidden: bool = False


@dataclass
class Measure:
    name: str
    dax: str
    format_string: str | None = None
    display_folder: str | None = None


@dataclass
class Table:
    name: str
    columns: list[Column] = field(default_factory=list)
    measures: list[Measure] = field(default_factory=list)
    has_partition: bool = False
    partition_kind: str | None = None


@dataclass
class Relationship:
    from_table: str
    from_column: str
    to_table: str
    to_column: str


@dataclass
class Visual:
    name: str
    visual_type: str
    x: int
    y: int
    width: int
    height: int
    bindings: list[tuple[str, str, str]] = field(default_factory=list)  # (role, entity, property)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def parse_tables(model_dir: Path = MODEL_DIR) -> dict[str, Table]:
    """Parse every ``definition/tables/*.tmdl`` file into Table objects."""
    tables: dict[str, Table] = {}
    for tmdl in sorted((model_dir / "definition" / "tables").glob("*.tmdl")):
        text = _read(tmdl)
        lines = text.split("\n")
        header = next(l for l in lines if l and not l.startswith(("\t", " ", "/")))
        if not header.startswith("table "):
            raise ValueError(f"{tmdl.name}: expected 'table' header, got {header!r}")
        table_name = header[len("table "):].strip().strip("'")
        table = Table(name=table_name)

        i = 0
        while i < len(lines):
            line = lines[i]
            stripped = line.lstrip("\t")
            depth = len(line) - len(stripped)

            if depth == 1 and stripped.startswith("column "):
                col_name = stripped[len("column "):].strip().strip("'")
                col = Column(name=col_name, data_type="")
                j = i + 1
                while j < len(lines):
                    nxt = lines[j].lstrip("\t")
                    ndepth = len(lines[j]) - len(nxt)
                    if ndepth <= 1 or not nxt.strip():
                        break
                    if ndepth == 2 and nxt.startswith("dataType:"):
                        col.data_type = nxt.split(":", 1)[1].strip()
                    elif ndepth == 2 and nxt.strip() == "isKey":
                        col.is_key = True
                    elif ndepth == 2 and nxt.strip() == "isHidden":
                        col.is_hidden = True
                    j += 1
                if not col.data_type:
                    raise ValueError(f"{tmdl.name}: column {col_name!r} has no dataType")
                table.columns.append(col)
                i = j
                continue

            if depth == 1 and stripped.startswith("measure "):
                m = re.match(r"measure\s+(.+?)\s*=\s*$", stripped)
                if not m:
                    raise ValueError(f"{tmdl.name}: malformed measure header {stripped!r}")
                measure_name = m.group(1).strip().strip("'")
                dax_lines: list[str] = []
                format_string: str | None = None
                display_folder: str | None = None
                j = i + 1
                while j < len(lines):
                    nxt = lines[j].lstrip("\t")
                    ndepth = len(lines[j]) - len(nxt)
                    if ndepth <= 1 or not nxt.strip():
                        break
                    if ndepth == 2 and nxt.startswith("formatString:"):
                        format_string = nxt.split(":", 1)[1].strip().strip('"')
                    elif ndepth == 2 and nxt.startswith("displayFolder:"):
                        display_folder = nxt.split(":", 1)[1].strip()
                    elif ndepth >= 3:
                        dax_lines.append(nxt)
                    j += 1
                measure = Measure(name=measure_name, dax=" ".join(dax_lines),
                                  format_string=format_string, display_folder=display_folder)
                if not measure.dax:
                    raise ValueError(f"{tmdl.name}: measure {measure_name!r} has no DAX body")
                table.measures.append(measure)
                i = j
                continue

            if depth == 1 and stripped.startswith("partition "):
                table.has_partition = True
                table.partition_kind = stripped.split("=", 1)[1].strip() if "=" in stripped else None
            i += 1

        tables[table_name] = table
    return tables


def parse_relationships(model_dir: Path = MODEL_DIR) -> list[Relationship]:
    text = _read(model_dir / "definition" / "relationships.tmdl")
    rels: list[Relationship] = []
    current: dict[str, str] = {}
    for line in text.split("\n"):
        stripped = line.strip()
        if stripped.startswith("relationship "):
            if current:
                rels.append(Relationship(**current))  # type: ignore[arg-type]
            current = {}
        elif stripped.startswith("fromColumn:"):
            table_col = stripped.split(":", 1)[1].strip()
            current["from_table"], current["from_column"] = _split_table_col(table_col)
        elif stripped.startswith("toColumn:"):
            table_col = stripped.split(":", 1)[1].strip()
            current["to_table"], current["to_column"] = _split_table_col(table_col)
    if current:
        rels.append(Relationship(**current))  # type: ignore[arg-type]
    return rels


def _split_table_col(ref: str) -> tuple[str, str]:
    """Split ``Orders.'Order Date'`` or ``Date.Date`` into (table, column)."""
    if "." not in ref:
        raise ValueError(f"malformed column reference {ref!r}")
    table, col = ref.split(".", 1)
    return table.strip(), col.strip().strip("'")


def parse_model_refs(model_dir: Path = MODEL_DIR) -> list[str]:
    text = _read(model_dir / "definition" / "model.tmdl")
    return [
        line.strip()[len("ref table "):].strip().strip("'")
        for line in text.split("\n")
        if line.strip().startswith("ref table ")
    ]


def parse_report(report_dir: Path = REPORT_DIR) -> tuple[str, list[Visual]]:
    """Parse the PBIR report into (page display name, visuals)."""
    pages_meta = json.loads(_read(report_dir / "definition" / "pages" / "pages.json"))
    page_names = pages_meta["pageOrder"]
    if len(page_names) != 1:
        raise ValueError(f"expected exactly one page, found {page_names}")

    page_dir = report_dir / "definition" / "pages" / page_names[0]
    page = json.loads(_read(page_dir / "page.json"))
    if page["name"] != page_names[0]:
        raise ValueError("pages.json pageOrder does not match page folder name")

    visuals: list[Visual] = []
    for visual_json in sorted((page_dir / "visuals").glob("*/visual.json")):
        doc = json.loads(_read(visual_json))
        pos = doc["position"]
        bindings: list[tuple[str, str, str]] = []
        query_state = doc["visual"].get("query", {}).get("queryState", {})
        for role, payload in query_state.items():
            for projection in payload.get("projections", []):
                field_obj = projection.get("field", {})
                if "Measure" in field_obj:
                    bindings.append((role, field_obj["Measure"]["Expression"]["SourceRef"]["Entity"],
                                     field_obj["Measure"]["Property"]))
                elif "Column" in field_obj:
                    bindings.append((role, field_obj["Column"]["Expression"]["SourceRef"]["Entity"],
                                     field_obj["Column"]["Property"]))
        visuals.append(Visual(
            name=doc["name"],
            visual_type=doc["visual"]["visualType"],
            x=int(pos["x"]), y=int(pos["y"]),
            width=int(pos["width"]), height=int(pos["height"]),
            bindings=bindings,
        ))
    return page["displayName"], visuals


def model_field_index(tables: dict[str, Table]) -> set[tuple[str, str]]:
    """(table, field) pairs available to the report: columns + measures."""
    fields: set[tuple[str, str]] = set()
    for table in tables.values():
        for col in table.columns:
            fields.add((table.name, col.name))
        for measure in table.measures:
            fields.add((table.name, measure.name))
    return fields


def unbound_fields(tables: dict[str, Table], visuals: list[Visual]) -> list[tuple[str, str, str]]:
    """Report bindings that do not resolve to a model column or measure."""
    fields = model_field_index(tables)
    problems: list[tuple[str, str, str]] = []
    for visual in visuals:
        for role, entity, prop in visual.bindings:
            if (entity, prop) not in fields:
                problems.append((visual.name, role, f"{entity}.{prop}"))
    return problems


def out_of_bounds(visuals: list[Visual]) -> list[str]:
    problems = []
    for v in visuals:
        if v.x < 0 or v.y < 0 or v.x + v.width > CANVAS_WIDTH or v.y + v.height > CANVAS_HEIGHT:
            problems.append(
                f"{v.name} at ({v.x},{v.y}) {v.width}x{v.height} exceeds "
                f"{CANVAS_WIDTH}x{CANVAS_HEIGHT} canvas"
            )
    return problems


def overlaps(visuals: list[Visual]) -> list[str]:
    problems: list[str] = []
    for i, a in enumerate(visuals):
        for b in visuals[i + 1:]:
            if a.x < b.x + b.width and b.x < a.x + a.width and a.y < b.y + b.height and b.y < a.y + a.height:
                problems.append(f"{a.name} overlaps {b.name}")
    return problems


def validate_project() -> dict[str, object]:
    """Run every structural check; returns a summary dict (raises on failure)."""
    tables = parse_tables()
    refs = parse_model_refs()
    rels = parse_relationships()
    page_name, visuals = parse_report()

    errors: list[str] = []

    if sorted(refs) != sorted(tables):
        errors.append(f"model refs {sorted(refs)} != table files {sorted(tables)}")

    for table in tables.values():
        if not table.has_partition:
            errors.append(f"table {table.name} has no partition")
        if table.partition_kind != "m":
            errors.append(f"table {table.name} partition kind is {table.partition_kind!r}, expected 'm'")

    field_index = model_field_index(tables)
    for rel in rels:
        if (rel.from_table, rel.from_column) not in field_index:
            errors.append(f"relationship from-field missing: {rel.from_table}.{rel.from_column}")
        if (rel.to_table, rel.to_column) not in field_index:
            errors.append(f"relationship to-field missing: {rel.to_table}.{rel.to_column}")

    errors.extend(f"unbound field: {v}.{r} -> {f}" for v, r, f in unbound_fields(tables, visuals))
    errors.extend(out_of_bounds(visuals))
    errors.extend(overlaps(visuals))

    if errors:
        raise AssertionError("PBIP project validation failed:\n- " + "\n- ".join(errors))

    return {
        "tables": {name: {"columns": len(t.columns), "measures": len(t.measures)}
                   for name, t in tables.items()},
        "relationships": len(rels),
        "page": page_name,
        "visuals": len(visuals),
        "field_bindings": sum(len(v.bindings) for v in visuals),
    }
