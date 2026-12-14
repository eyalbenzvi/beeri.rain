"""Shared logic: parse the kibbutz site's daily rain page, and merge it with the Excel table.

Merge rules (per month of each season):
- a month present in only one source takes that source's value
- a month present in both takes the larger value
- September rain is added to October of the season that starts that autumn
"""
import email, html, json, pathlib, re

R = pathlib.Path(__file__).resolve().parent.parent
XLSX_JSON = R / "data/rain-xlsx.json"   # derived from the Excel table
DAILY_JSON = R / "data/daily.json"      # daily records collected from the kibbutz site
RAIN_JSON = R / "data/rain.json"        # merged, what the site is built from

ROW = re.compile(r'<tr id="tr_(\d+)".*?id="td_f1_\1"[^>]*>(.*?)</td>.*?id="td_f2_\1"[^>]*>(.*?)</td>', re.S)
_text = lambda c: html.unescape(re.sub(r"<[^>]+>", "", c)).strip()


def page_html(raw: bytes) -> str:
    """Accepts a saved .html or a browser .mht archive, returns the main page HTML."""
    if raw.lstrip()[:5].lower() in (b"from:", b"mime-") or b"multipart/related" in raw[:2000]:
        for part in email.message_from_bytes(raw).walk():
            if part.get_content_type() == "text/html":
                raw = part.get_payload(decode=True)
                break
    return raw.decode("utf-8", "replace")


def parse_daily(page: str) -> dict:
    """Returns {record id: [iso date, mm]} from the results table."""
    out = {}
    for rid, d, v in ROW.findall(page):
        m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", _text(d))
        v = _text(v).replace(",", "")
        if not m or not re.fullmatch(r"\d+(\.\d+)?", v):
            raise ValueError(f"unexpected row {rid}: {_text(d)!r} {v!r}")
        dd, mm, yy = map(int, m.groups())
        out[rid] = [f"{yy:04d}-{mm:02d}-{dd:02d}", float(v)]
    return out


def hebrew_year(start: int) -> str:
    """Hebrew year label of the season that starts in autumn `start`, e.g. 2026 -> תשפ"ז."""
    n, s = (start + 3761) % 1000, ""
    for val, ch in ((400, "ת"), (300, "ש"), (200, "ר"), (100, "ק")):
        while n >= val:
            s, n = s + ch, n - val
    if n in (15, 16):
        s, n = s + "ט" + "וז"[n - 15], 0
    for val, ch in zip((90, 80, 70, 60, 50, 40, 30, 20, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1), "צפעסנמלכיטחזוהדגבא"):
        if n >= val:
            s, n = s + ch, n - val
    return s[:-1] + '"' + s[-1]


def merge() -> list:
    rows = json.loads(XLSX_JSON.read_text(encoding="utf-8"))
    daily = json.loads(DAILY_JSON.read_text(encoding="utf-8")) if DAILY_JSON.exists() else {}
    web, sept = {}, {}                     # (season, month index Oct=0..Jun=8) -> mm ; season -> September mm
    for date, v in daily.values():
        y, m = int(date[:4]), int(date[5:7])
        if m == 9:
            sept[y] = sept.get(y, 0) + v
        elif m >= 10:
            web[(y, m - 10)] = web.get((y, m - 10), 0) + v
        elif m <= 6:
            web[(y - 1, m + 2)] = web.get((y - 1, m + 2), 0) + v
        else:
            print("ignored summer record:", date, v)
    seasons = {k[0] for k in web} | set(sept)
    for y in range(rows[-1][0] + 1, max(seasons, default=0) + 1):
        rows.append([y, hebrew_year(y), [None] * 9, 0])
    for row in rows:
        y, months = row[0], row[2]
        if y not in seasons:
            continue
        if months is None:
            months = row[2] = [None] * 9
        for k in range(9):
            w = web.get((y, k))
            if w is not None:
                months[k] = round(w if months[k] is None else max(months[k], w), 1)
        if y in sept:
            months[0] = round((months[0] or 0) + sept[y], 1)
        row[3] = round(sum(v for v in months if v is not None), 1)
    RAIN_JSON.write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"rain.json: {len(rows)} seasons, {rows[0][0]} to {rows[-1][0]}, {len(daily)} daily records merged")
    return rows
