#!/usr/bin/env python3
"""Converts data/rain-source.xlsx to data/rain-xlsx.json, verifies it, and re-merges data/rain.json.
Usage: python3 scripts/xlsx_to_json.py   (needs: pip install openpyxl)
Row format: [season start year, Hebrew year, [Oct..Jun] or null, season total].
Blank cells stay null (no record). Stops with an error if a row's months do not sum to its total."""
import json, pathlib, re, openpyxl
import rainlib
R = pathlib.Path(__file__).resolve().parent.parent
ws = openpyxl.load_workbook(R / "data/rain-source.xlsx", data_only=True).active
FIRST = 1946
rows = []
for i, r in enumerate(ws.iter_rows(min_row=3, values_only=True)):
    if r[0] is None or not isinstance(r[10], (int, float)):
        break
    label, start = str(r[0]).strip(), FIRST + i
    heb = re.split(r"[\s\-]+", label)[0]
    if not heb.startswith("תש"):
        print("fixed Hebrew label:", heb); heb = "ת" + heb[1:]
    if int(re.search(r"(\d{4})", label).group(1)) != start:
        print("label year differs from row position (typo in sheet?):", label, "->", start)
    months = [round(float(v), 1) if isinstance(v, (int, float)) else None for v in r[1:10]]
    total = round(float(r[10]), 1)
    has = any(v is not None for v in months)
    if has:
        s = round(sum(v for v in months if v is not None), 1)
        assert abs(s - total) < 0.05, f"{label}: months sum {s} != total {total}"
    rows.append([start, heb, months if has else None, total])
rainlib.XLSX_JSON.write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(len(rows), "seasons written,", rows[0][0], "to", rows[-1][0])
rainlib.merge()
