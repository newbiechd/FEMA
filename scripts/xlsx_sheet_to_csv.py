from __future__ import annotations

import argparse
import csv
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET

NS = {
    "a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
REL_NS = {"rel": "http://schemas.openxmlformats.org/package/2006/relationships"}


def shared_strings(z: ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in z.namelist():
        return []
    root = ET.fromstring(z.read("xl/sharedStrings.xml"))
    return ["".join(t.text or "" for t in si.findall(".//a:t", NS)) for si in root.findall("a:si", NS)]


def sheets(z: ZipFile) -> dict[str, str]:
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    rid_to_target = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels.findall("rel:Relationship", REL_NS)}
    result = {}
    for sheet in wb.findall(".//a:sheet", NS):
        rid = sheet.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
        target = rid_to_target[rid]
        if not target.startswith("xl/"):
            target = "xl/" + target
        result[sheet.attrib["name"]] = target
    return result


def cell_ref_to_col(ref: str) -> int:
    letters = "".join(ch for ch in ref if ch.isalpha())
    col = 0
    for ch in letters:
        col = col * 26 + ord(ch.upper()) - ord("A") + 1
    return col - 1


def cell_value(cell: ET.Element, strings: list[str]) -> str:
    value = cell.find("a:v", NS)
    if value is None:
        inline = cell.find(".//a:t", NS)
        return inline.text if inline is not None else ""
    raw = value.text or ""
    if cell.attrib.get("t") == "s":
        return strings[int(raw)]
    return raw


def iter_rows(z: ZipFile, sheet_path: str, strings: list[str]):
    root = ET.fromstring(z.read(sheet_path))
    for row in root.findall(".//a:sheetData/a:row", NS):
        values: list[str] = []
        for cell in row.findall("a:c", NS):
            ref = cell.attrib.get("r", "")
            col = cell_ref_to_col(ref) if ref else len(values)
            while len(values) < col:
                values.append("")
            values.append(cell_value(cell, strings))
        yield values


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--sheet", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.input) as z:
        all_sheets = sheets(z)
        if args.sheet not in all_sheets:
            raise SystemExit(f"unknown sheet {args.sheet!r}; available: {', '.join(all_sheets)}")
        strings = shared_strings(z)
        with args.output.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            count = 0
            for row in iter_rows(z, all_sheets[args.sheet], strings):
                writer.writerow(row)
                count += 1
    print(f"wrote {count} rows to {args.output}")


if __name__ == "__main__":
    main()
