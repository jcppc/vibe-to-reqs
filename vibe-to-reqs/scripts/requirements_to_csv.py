#!/usr/bin/env python3
"""Convert requirement objects from JSON into CSV and optionally Excel (.xlsx)."""

import argparse
import csv
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile

FIELDS = [
    "req_id", "captured_at", "source", "user", "requirement", "category",
    "requirement_type", "rationale", "evidence", "confidence", "status", "notes",
]
ENUMS = {
    "category": {"functional", "usability", "reliability", "performance", "security", "privacy", "compatibility", "accessibility", "maintainability", "deployment", "other"},
    "requirement_type": {"explicit", "implicit"},
    "confidence": {"high", "medium", "low"},
    "status": {"proposed", "confirmed", "implemented", "deferred", "rejected"},
}
XLSX_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"


def excel_column(number):
    result = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        result = chr(65 + remainder) + result
    return result


def merge_by_req_id(existing, updates):
    """Keep row order while replacing existing entries with matching req_id values."""
    merged = []
    positions = {}
    for row in existing + updates:
        item = {field: row.get(field, "") or "" for field in FIELDS}
        key = item["req_id"]
        if key in positions:
            merged[positions[key]] = item
        else:
            positions[key] = len(merged)
            merged.append(item)
    return merged


def read_existing_xlsx(path):
    """Read the serializer's inline-string workbook format before appending."""
    try:
        with ZipFile(path) as archive:
            root = ET.fromstring(archive.read("xl/worksheets/sheet1.xml"))
        rows = []
        for row in root.findall(f".//{{{XLSX_NS}}}sheetData/{{{XLSX_NS}}}row"):
            values = [""] * len(FIELDS)
            for cell in row.findall(f"{{{XLSX_NS}}}c"):
                letters = "".join(ch for ch in cell.attrib.get("r", "") if ch.isalpha())
                col = 0
                for letter in letters.upper():
                    col = col * 26 + ord(letter) - 64
                if col and col <= len(FIELDS):
                    node = cell.find(f"{{{XLSX_NS}}}is/{{{XLSX_NS}}}t")
                    values[col - 1] = node.text or "" if node is not None else ""
            rows.append(values)
        if not rows or rows[0] != FIELDS:
            raise ValueError("Existing Excel workbook does not match the canonical schema; refusing to append")
        return [dict(zip(FIELDS, row)) for row in rows[1:]]
    except (KeyError, OSError, ET.ParseError) as exc:
        raise ValueError("Could not read existing Excel workbook in the skill's format; refusing to overwrite it") from exc


def write_xlsx(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = [FIELDS] + [[str(row.get(field, "") or "") for field in FIELDS] for row in rows]
    xml_rows = []
    for row_index, values in enumerate(data, 1):
        cells = []
        for col_index, value in enumerate(values, 1):
            ref = f"{excel_column(col_index)}{row_index}"
            cells.append(f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">{escape(value)}</t></is></c>')
        xml_rows.append(f'<row r="{row_index}">{"".join(cells)}</row>')
    last_ref = f"{excel_column(len(FIELDS))}{len(data)}"
    sheet = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="{XLSX_NS}" xmlns:r="{REL_NS}">'
        '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
        f'<sheetFormatPr defaultRowHeight="15"/><sheetData>{"".join(xml_rows)}</sheetData><autoFilter ref="A1:{last_ref}"/></worksheet>')
    types = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>')
    with ZipFile(path, "w", ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", types)
        archive.writestr("_rels/.rels", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="{PKG_REL_NS}"><Relationship Id="rId1" Type="{REL_NS}/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        archive.writestr("xl/workbook.xml", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="{XLSX_NS}" xmlns:r="{REL_NS}"><sheets><sheet name="Requirements" sheetId="1" r:id="rId1"/></sheets></workbook>')
        archive.writestr("xl/_rels/workbook.xml.rels", f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="{PKG_REL_NS}"><Relationship Id="rId1" Type="{REL_NS}/worksheet" Target="worksheets/sheet1.xml"/></Relationships>')
        archive.writestr("xl/worksheets/sheet1.xml", sheet)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", help="JSON file containing an array or {requirements:[...]}; defaults to stdin")
    parser.add_argument("-o", "--output", default="requirements.csv", help="CSV output path (default: requirements.csv)")
    parser.add_argument("--excel", default="requirements.xlsx", help="Excel .xlsx output path (default: requirements.xlsx)")
    parser.add_argument("--source", help="Default source label for rows without one")
    parser.add_argument("--user", help="Default user name or handle; defaults to the tag 'person'")
    args = parser.parse_args()

    try:
        raw = Path(args.input).read_text(encoding="utf-8") if args.input else sys.stdin.read()
        payload = json.loads(raw)
        rows = payload.get("requirements") if isinstance(payload, dict) else payload
        if not isinstance(rows, list) or not rows:
            raise ValueError("Input must be a non-empty JSON array or an object with a non-empty 'requirements' array")
        if Path(args.output).resolve() == Path(args.excel).resolve():
            raise ValueError("CSV and Excel outputs must use different file paths")
        if Path(args.excel).exists() and Path(args.excel).stat().st_size:
            read_existing_xlsx(Path(args.excel))
        for index, row in enumerate(rows, 1):
            if not isinstance(row, dict) or not str(row.get("requirement", "")).strip():
                raise ValueError(f"Row {index} must be an object with a non-empty requirement")
            for key, allowed in ENUMS.items():
                val = row.get(key)
                if val is not None and val not in allowed:
                    raise ValueError(f"Row {index}: invalid {key} {val!r}; expected one of {', '.join(sorted(allowed))}")

        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        exists = output.exists() and output.stat().st_size > 0
        existing_csv = []
        if exists:
            with output.open("r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                header = reader.fieldnames or []
                existing_csv = list(reader)
            if header != FIELDS:
                raise ValueError("Existing CSV header does not match the canonical schema; refusing to append")
        excel_path = Path(args.excel)
        existing_excel = read_existing_xlsx(excel_path) if excel_path.exists() and excel_path.stat().st_size else []
        now = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
        normalized_rows = []
        for row in rows:
            item = {field: row.get(field, "") for field in FIELDS}
            item["req_id"] = item["req_id"] or str(uuid.uuid4())
            item["captured_at"] = item["captured_at"] or now
            item["source"] = item["source"] or args.source or ""
            item["user"] = item["user"] or args.user or "person"
            item["status"] = item["status"] or "proposed"
            normalized_rows.append(item)
        csv_rows = merge_by_req_id(existing_csv, normalized_rows)
        excel_rows = merge_by_req_id(existing_excel, normalized_rows)
        with output.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(csv_rows)
        print(f"Wrote {len(rows)} requirement(s) to {output}")
        write_xlsx(excel_path, excel_rows)
        print(f"Wrote {len(rows)} requirement(s) to {excel_path}")
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
