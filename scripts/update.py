#!/usr/bin/env python3
"""Pulls the daily rain records from the kibbutz site, merges them with the Excel table and rebuilds.
Usage: python3 scripts/update.py            fetch the live page
       python3 scripts/update.py FILE...    read pages saved from a browser (.html or .mht) instead
Nothing is written unless a record is new or changed, so an hourly run with no news leaves the repo untouched.
Exit code 3 means the site refused the request or could not be reached; nothing is changed in that case."""
import json, subprocess, sys, urllib.error, urllib.request
import rainlib

URL = ("https://www.beeri.org.il/cgi-webaxy/sal/sal.pl?lang=he&ID=785129_beeri&dbid=rain&act=search2"
       "&skin=outerTemplate_manager=placeData%20page_dashboard&rc=1&sid=916")

if sys.argv[1:]:
    pages = [open(f, "rb").read() for f in sys.argv[1:]]
else:
    try:
        pages = [urllib.request.urlopen(URL, timeout=60).read()]
    except urllib.error.HTTPError as e:
        print(f"the source site refused the request: HTTP {e.code}")
        sys.exit(3)
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        print(f"the source site could not be reached: {e}")
        sys.exit(3)
new = {}
for raw in pages:
    new.update(rainlib.parse_daily(rainlib.page_html(raw)))
if not new:
    sys.exit("no rain records found in the page; its structure may have changed")
daily = json.loads(rainlib.DAILY_JSON.read_text(encoding="utf-8")) if rainlib.DAILY_JSON.exists() else {}
before = dict(daily)
changed = sum(1 for k in new if before.get(k) != new[k])
if not changed:
    print(f"{len(new)} records read, nothing new; {len(daily)} kept in total, nothing written")
    sys.exit(0)
daily.update(new)
daily = dict(sorted(daily.items(), key=lambda kv: (kv[1][0], int(kv[0]))))
rainlib.DAILY_JSON.write_text("{\n" + ",\n".join(f'"{k}":{json.dumps(v)}' for k, v in daily.items()) + "\n}\n", encoding="utf-8")
print(f"{len(new)} records read, {changed} new or changed, {len(daily)} kept in total")
rainlib.merge()
subprocess.run([sys.executable, str(rainlib.R / "scripts/build.py")], check=True)
