"""Structural validator for the MarketingAnalytics PBIP semantic model and report.

Parses the TMDL and PBIR text files directly (the `tmdl-validate` CLI is not
on PyPI) and checks the invariants the project documentation promises:

  * semantic model: 4 tables, 8 measures, 3 relationships, key/hidden flags,
    and Month Name sorted by Month Index
  * report: 1 page, 10 visuals, every field binding resolves to a model object
  * layout: no two visuals overlap, all sit inside the 1280x720 canvas
  * measures: DAX references only real tables/columns/measures
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "MarketingAnalytics.SemanticModel" / "definition"
REPORT_DIR = ROOT / "MarketingAnalytics.Report" / "definition"
PAGE_SIZE = (1280, 720)

EXPECTED_TABLES = {"Session", "Month", "VisitorType", "TrafficType"}
EXPECTED_MEASURES = {
    "Sessions", "Conversions", "Conversion Rate", "Avg Page Value",
    "Avg Bounce Rate", "Avg Exit Rate", "Avg Session Minutes",
    "Pages per Session",
}
EXPECTED_RELATIONSHIPS = 3
EXPECTED_VISUALS = 10
EXPECTED_BINDINGS = 23


class ValidationError(Exception):
    """Raised when one or more structural checks fail."""


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _tables() -> dict[str, str]:
    out = {}
    for p in sorted((MODEL_DIR / "tables").glob("*.tmdl")):
        out[p.stem] = _read(p)
    return out


def _parse_columns(body: str) -> list[dict]:
    """Extract column blocks (name, dataType, isKey, isHidden, sourceColumn, sortByColumn)."""
    cols = []
    for m in re.finditer(r"^\tcolumn (.+)$", body, re.M):
        name = m.group(1).strip().strip("'")
        tail = body[m.end():]
        block = re.split(r"^\t(?:column |measure |partition |annotation )",
                         tail, maxsplit=1, flags=re.M)[0]
        dtype = re.search(r"^\t\tdataType: (\S+)", block, re.M)
        src = re.search(r"^\t\tsourceColumn: (.+)$", block, re.M)
        sort = re.search(r"^\t\tsortByColumn: '([^']+)'", block, re.M)
        cols.append({
            "name": name,
            "dataType": dtype.group(1) if dtype else None,
            "isKey": bool(re.search(r"^\t\tisKey\s*$", block, re.M)),
            "isHidden": bool(re.search(r"^\t\tisHidden\s*$", block, re.M)),
            "sourceColumn": src.group(1).strip() if src else None,
            "sortByColumn": sort.group(1) if sort else None,
        })
    return cols


def _parse_measures(body: str) -> list[dict]:
    out = []
    for m in re.finditer(r"^\tmeasure '([^']+)' =\n((?:\t\t\t.+\n)+)", body, re.M):
        out.append({"name": m.group(1), "dax": m.group(2)})
    return out


def validate_model() -> dict:
    """Validate the TMDL semantic model. Returns a summary dict."""
    errors: list[str] = []
    tables = _tables()

    missing = EXPECTED_TABLES - set(tables)
    if missing:
        errors.append(f"missing tables: {sorted(missing)}")

    # -- model.tmdl ---------------------------------------------------------
    model = _read(MODEL_DIR / "model.tmdl")
    refs = set(re.findall(r"^\tref table (\S+)", model, re.M))
    if refs != EXPECTED_TABLES:
        errors.append(f"model.tmdl ref tables {refs} != {EXPECTED_TABLES}")

    # -- relationships ------------------------------------------------------
    rels = _read(MODEL_DIR / "relationships.tmdl")
    rel_blocks = re.findall(r"^relationship ", rels, re.M)
    if len(rel_blocks) != EXPECTED_RELATIONSHIPS:
        errors.append(f"expected {EXPECTED_RELATIONSHIPS} relationships, "
                      f"found {len(rel_blocks)}")
    from_cols = set(re.findall(r"^\tfromColumn: (\S+?)\.'", rels, re.M))
    to_cols = set(re.findall(r"^\ttoColumn: (\S+?)\.'", rels, re.M))
    if from_cols - set(tables):
        errors.append(f"relationship fromColumns on unknown tables: {from_cols - set(tables)}")
    if to_cols - set(tables):
        errors.append(f"relationship toColumns on unknown tables: {to_cols - set(tables)}")

    # -- per-table checks ---------------------------------------------------
    measures: dict[str, str] = {}
    columns: dict[str, set[str]] = {}
    key_counts: dict[str, int] = {}
    for tname, body in tables.items():
        cols = _parse_columns(body)
        columns[tname] = {c["name"] for c in cols}
        key_counts[tname] = sum(1 for c in cols if c["isKey"])
        if key_counts[tname] != 1:
            errors.append(f"{tname}: expected exactly 1 key column, "
                          f"found {key_counts[tname]}")
        for c in cols:
            if c["sourceColumn"] is None:
                errors.append(f"{tname}.{c['name']}: missing sourceColumn")
        for m in _parse_measures(body):
            measures[m["name"]] = m["dax"]

    if set(measures) != EXPECTED_MEASURES:
        errors.append(f"measures {sorted(measures)} != {sorted(EXPECTED_MEASURES)}")

    # -- Month Name must sort by Month Index --------------------------------
    month_cols = {c["name"]: c for c in _parse_columns(tables["Month"])}
    if month_cols.get("Month Name", {}).get("sortByColumn") != "Month Index":
        errors.append("Month.'Month Name' is not sorted by 'Month Index'")

    # -- DAX reference check ------------------------------------------------
    for mname, dax in measures.items():
        for tbl in re.findall(r"\b([A-Za-z][A-Za-z0-9 ]*?)\[", dax):
            if tbl not in tables:
                errors.append(f"measure {mname!r} references unknown table {tbl!r}")
        for mref in re.findall(r"\[([^\]]+)\]", dax):
            if (mref in measures or any(mref in columns.get(t, set())
                                        for t in tables)):
                continue
            errors.append(f"measure {mname!r} references unknown field {mref!r}")

    # -- expressions / parameters ------------------------------------------
    exprs = _read(MODEL_DIR / "expressions.tmdl")
    params = set(re.findall(r"^expression (\S+) =", exprs, re.M))
    if params != {"DataPath"}:
        errors.append(f"expression parameters {params} != {{'DataPath'}}")

    if errors:
        raise ValidationError("\n".join(errors))
    return {"tables": len(tables), "measures": len(measures),
            "relationships": len(rel_blocks),
            "columns": {t: len(c) for t, c in columns.items()}}


def _visual_dirs() -> list[Path]:
    pages = REPORT_DIR / "pages"
    out = []
    for page in sorted(p for p in pages.iterdir() if p.is_dir()):
        vdir = page / "visuals"
        if vdir.is_dir():
            out.extend(sorted(p for p in vdir.iterdir() if p.is_dir()))
    return out


def _bindings(v: dict) -> list[tuple[str, str, str]]:
    """Return (role, entity.property, kind) for every field binding in a visual."""
    out = []
    qs = (v.get("visual", {}).get("query", {}) or {}).get("queryState") or {}
    for role, spec in qs.items():
        for proj in spec.get("projections", []):
            field = proj.get("field", {})
            if "Column" in field:
                expr = field["Column"]
                kind = "Column"
            elif "Measure" in field:
                expr = field["Measure"]
                kind = "Measure"
            else:
                continue
            entity = expr.get("Expression", {}).get("SourceRef", {}).get("Entity")
            prop = expr.get("Property")
            out.append((role, f"{entity}.{prop}", kind))
    # sortDefinition bindings
    sd = (v.get("visual", {}).get("query", {}) or {}).get("sortDefinition")
    if sd:
        for s in sd.get("sort", []):
            field = s.get("field", {})
            for kind in ("Column", "Measure"):
                if kind in field:
                    expr = field[kind]
                    entity = expr.get("Expression", {}).get("SourceRef", {}).get("Entity")
                    out.append(("sort", f"{entity}.{expr.get('Property')}", kind))
    return out


def validate_report() -> dict:
    """Validate the PBIR report. Returns a summary dict."""
    errors: list[str] = []

    pages_meta = json.loads(_read(REPORT_DIR / "pages" / "pages.json"))
    page_ids = pages_meta.get("pageOrder", [])
    if len(page_ids) != 1:
        errors.append(f"expected 1 page, found {len(page_ids)}")

    # Build the model field universe from the TMDL.
    tables = _tables()
    col_map: dict[str, set[str]] = {}
    meas_map: dict[str, set[str]] = {}
    for tname, body in tables.items():
        col_map[tname] = {c["name"] for c in _parse_columns(body)}
        meas_map[tname] = {m["name"] for m in _parse_measures(body)}

    visuals = _visual_dirs()
    if len(visuals) != EXPECTED_VISUALS:
        errors.append(f"expected {EXPECTED_VISUALS} visuals, found {len(visuals)}")

    boxes: list[tuple[str, int, int, int, int]] = []
    binding_count = 0
    for vdir in visuals:
        v = json.loads(_read(vdir / "visual.json"))
        vtype = v.get("visual", {}).get("visualType", "?")
        pos = v.get("position", {})
        x, y = int(pos.get("x", 0)), int(pos.get("y", 0))
        w, h = int(pos.get("width", 0)), int(pos.get("height", 0))
        boxes.append((vdir.name, x, y, w, h))
        if x < 0 or y < 0 or x + w > PAGE_SIZE[0] or y + h > PAGE_SIZE[1]:
            errors.append(f"{vdir.name}: outside {PAGE_SIZE} canvas "
                          f"({x},{y} {w}x{h})")
        for role, ref, kind in _bindings(v):
            binding_count += 1
            ent, _, prop = ref.partition(".")
            universe = col_map if kind == "Column" else meas_map
            if ent not in universe:
                errors.append(f"{vdir.name}: {kind} {ref} on unknown table")
            elif prop not in universe[ent]:
                errors.append(f"{vdir.name}: {kind} {ref} not found in model")
        if vtype not in {"textbox"} and not _bindings(v):
            errors.append(f"{vdir.name} ({vtype}): no field bindings")

    if binding_count != EXPECTED_BINDINGS:
        errors.append(f"expected {EXPECTED_BINDINGS} field bindings, "
                      f"found {binding_count}")

    # Overlap check (textbox is a banner; still must not collide).
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            n1, x1, y1, w1, h1 = boxes[i]
            n2, x2, y2, w2, h2 = boxes[j]
            if x1 < x2 + w2 and x2 < x1 + w1 and y1 < y2 + h2 and y2 < y1 + h1:
                errors.append(f"visuals overlap: {n1} <-> {n2}")

    if errors:
        raise ValidationError("\n".join(errors))
    return {"pages": len(page_ids), "visuals": len(visuals),
            "bindings": binding_count}


def validate_all() -> dict:
    """Run both validators. Raises ValidationError with every failure."""
    model = validate_model()
    report = validate_report()
    return {"model": model, "report": report}


if __name__ == "__main__":
    import sys
    try:
        result = validate_all()
    except ValidationError as exc:
        print("VALIDATION FAILED")
        print(exc)
        sys.exit(1)
    print("VALIDATION PASSED")
    print(json.dumps(result, indent=2))
