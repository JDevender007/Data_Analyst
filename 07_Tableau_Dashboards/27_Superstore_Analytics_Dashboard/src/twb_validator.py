"""Content validator for the Tableau workbook (TWB <-> CSV consistency).

The toolkit's `validate_twb.py` checks Tableau's cross-section semantics and
the official XSD checks structure. This module checks the project-specific
contract: the TWB declares exactly the CSV's columns in all four required
locations, every field a worksheet references exists in the CSV, and every
dashboard zone points at a real worksheet.
"""

from __future__ import annotations

import csv
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TWB = ROOT / "Tableau" / "Superstore.twb"
CSV = ROOT / "Dataset" / "raw" / "superstore.csv"

EXPECTED_SHEETS = {"Sales by Category", "Profit by Region", "Sales Trend by Month",
                   "Sales by Segment", "Profit by Sub-Category"}
EXPECTED_DASHBOARD = "Superstore Overview"
WORKBOOK_VERSION = "18.1"
SOURCE_BUILD = "2025.1.10 (20251.25.1121.1650)"

INTERNAL_PREFIXES = ("federated.", "textscan.", "__tableau_internal")


class ValidationError(Exception):
    """Raised when one or more workbook checks fail."""


def csv_columns() -> list[str]:
    with open(CSV, newline="", encoding="utf-8") as fh:
        return next(csv.reader(fh))


def _field_tokens(el: ET.Element) -> set[str]:
    """Every bracketed field token referenced anywhere in a subtree."""
    tokens: set[str] = set()
    for node in el.iter():
        values = list(node.attrib.values())
        if node.text:
            values.append(node.text)
        for value in values:
            for tok in re.findall(r"\[([^\]]+)\]", value):
                tokens.add(tok)
    return tokens


def _resolve_token(tok: str) -> str | None:
    """Map a token to a CSV field name, or None when it is internal."""
    if tok.startswith(INTERNAL_PREFIXES):
        return None
    if ":" in tok:
        parts = tok.split(":")
        if len(parts) == 3:
            return parts[1]
        return None
    return tok


def validate_workbook() -> dict:
    """Run every content check. Returns a summary dict."""
    errors: list[str] = []
    cols = csv_columns()
    root = ET.parse(TWB).getroot()

    # -- workbook identity --------------------------------------------------
    if root.get("version") != WORKBOOK_VERSION:
        errors.append(f"workbook version {root.get('version')!r} != {WORKBOOK_VERSION!r}")
    if root.get("source-build") != SOURCE_BUILD:
        errors.append(f"source-build {root.get('source-build')!r} != {SOURCE_BUILD!r}")

    # -- datasource connection ---------------------------------------------
    conn = root.find(".//named-connection/connection")
    if conn is None or conn.get("class") != "textscan":
        errors.append("missing textscan named connection")
    else:
        if conn.get("filename") != "superstore.csv":
            errors.append(f"connection filename {conn.get('filename')!r} != 'superstore.csv'")
        if conn.get("directory") != ".":
            errors.append(f"connection directory {conn.get('directory')!r} != '.'")

    # -- 4-way column declaration ------------------------------------------
    ds = root.find("./datasources/datasource")
    relation_cols = [c.get("name") for c in ds.findall("./connection/relation/columns/column")]
    meta_cols = [r.find("remote-name").text for r in ds.findall(".//metadata-records/metadata-record[@class='column']")]
    graph_cols = [c.get("name") for c in ds.findall(".//object-graph//relation/columns/column")]
    direct_cols = [c.get("name")[1:-1] for c in ds.findall("column")
                   if c.get("name", "").startswith("[") and c.get("name", "").endswith("]")
                   and ":" not in c.get("name", "") and "internal_object_id" not in c.get("name", "")]
    for label, declared in [("relation", relation_cols), ("metadata", meta_cols),
                            ("object-graph", graph_cols), ("datasource", direct_cols)]:
        if declared != cols:
            errors.append(f"{label} columns {declared} != CSV columns {cols}")

    # -- field references resolve to CSV columns ---------------------------
    col_set = set(cols)
    for section in ("worksheets", "windows"):
        for el in root.findall(f"./{section}"):
            for tok in _field_tokens(el):
                field = _resolve_token(tok)
                if field is not None and field not in col_set:
                    errors.append(f"{section}: field token [{tok}] does not resolve to a CSV column")

    # -- worksheets / dashboard / windows ----------------------------------
    sheet_names = {ws.get("name") for ws in root.findall("./worksheets/worksheet")}
    if sheet_names != EXPECTED_SHEETS:
        errors.append(f"worksheets {sorted(sheet_names)} != {sorted(EXPECTED_SHEETS)}")

    dash = root.find("./dashboards/dashboard")
    if dash is None:
        errors.append("missing dashboard")
        dash_zones = []
    else:
        if dash.get("name") != EXPECTED_DASHBOARD:
            errors.append(f"dashboard name {dash.get('name')!r} != {EXPECTED_DASHBOARD!r}")
        dash_zones = [z.get("name") for z in dash.iter("zone") if z.get("name")]
        for zone_name in dash_zones:
            if zone_name not in sheet_names:
                errors.append(f"dashboard zone references unknown sheet {zone_name!r}")
        if set(dash_zones) != EXPECTED_SHEETS:
            errors.append(f"dashboard shows {sorted(set(dash_zones))} != all sheets")

    win_names = {w.get("name") for w in root.findall("./windows/window")}
    for sheet in sheet_names | {EXPECTED_DASHBOARD}:
        if sheet not in win_names:
            errors.append(f"missing window for {sheet!r}")
    dash_win = root.find(f"./windows/window[@class='dashboard']")
    vp_names = {vp.get("name") for vp in dash_win.findall(".//viewpoint")} if dash_win is not None else set()
    if dash_win is None:
        errors.append("missing dashboard window")
    elif dash_win.get("maximized") != "true":
        errors.append("dashboard window is not maximized")
    elif vp_names != sheet_names:
        errors.append(f"dashboard viewpoints {sorted(vp_names)} != worksheets")

    # -- zone id uniqueness + zone-style last ------------------------------
    if dash is not None:
        ids = [z.get("id") for z in dash.iter("zone") if z.get("id")]
        if len(ids) != len(set(ids)):
            errors.append("duplicate zone ids")
        for z in dash.iter("zone"):
            children = list(z)
            styles = [i for i, c in enumerate(children) if c.tag == "zone-style"]
            if styles and styles[-1] != len(children) - 1:
                errors.append(f"zone {z.get('id')}: zone-style is not the last child")

    if errors:
        raise ValidationError("\n".join(errors))
    return {"worksheets": len(sheet_names), "dashboard_zones": len(set(dash_zones)),
            "csv_columns": len(cols), "declared_in": 4}


if __name__ == "__main__":
    import sys
    try:
        result = validate_workbook()
    except ValidationError as exc:
        print("VALIDATION FAILED")
        print(exc)
        sys.exit(1)
    print("VALIDATION PASSED")
    print(result)
