#!/usr/bin/env python3
"""Builds index.html (single closed file) from src/index.src.html + data + fonts + logo.
Usage: python3 scripts/build.py   (no dependencies beyond the standard library)"""
import base64, json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
UR = {"hebrew": "U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F",
      "latin": "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"}
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
css = ""
for fam, name, weights in (("fredoka", "Fredoka", (500, 700)), ("assistant", "Assistant", (400, 700))):
    for w in weights:
        for sub in ("hebrew", "latin"):
            f = R / "assets/fonts" / f"{fam}-{sub}-{w}-normal.woff2"
            css += (f"@font-face{{font-family:'{name}';font-weight:{w};font-style:normal;font-display:swap;"
                    f"src:url(data:font/woff2;base64,{b64(f)}) format('woff2');unicode-range:{UR[sub]}}}\n")
src = (R / "src/index.src.html").read_text(encoding="utf-8")
# daily records from the kibbutz site, summed per day: [[iso date, mm], ...]
days = {}
dj = R / "data/daily.json"
for date, v in (json.loads(dj.read_text(encoding="utf-8")).values() if dj.exists() else []):
    days[date] = round(days.get(date, 0) + v, 1)
daily = json.dumps(sorted(days.items()), separators=(",", ":"))
for mark in ("/*FONTS*/", "/*LOGO*/", "/*DATA*/", "/*DAILY*/"):
    assert src.count(mark) == 1, f"placeholder {mark} must appear exactly once"
out = (src.replace("/*FONTS*/", css)
          .replace("/*LOGO*/", "data:image/jpeg;base64," + b64(R / "assets/logo.jpg"))
          .replace("/*DAILY*/", daily)
          .replace("/*DATA*/", (R / "data/rain.json").read_text(encoding="utf-8").strip()))
(R / "index.html").write_text(out, encoding="utf-8")
print(f"index.html written, {len(out):,} chars")
