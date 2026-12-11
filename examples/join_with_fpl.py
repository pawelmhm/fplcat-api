"""Join FPL Cat projections onto Fantasy Premier League's official API.

FPL's own API (https://fantasy.premierleague.com/api/bootstrap-static/) has every player's stats, ownership and
`ep_next`, FPL's rough expected points. FPL Cat's `id` is the same element id, so the two join directly. This prints
the players where the FPL Cat model and FPL's ep_next disagree most, with their ownership.

Run: python examples/join_with_fpl.py   (standard library only; one call to each API)
"""
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fplcat import FplCat

UA = {"User-Agent": "Mozilla/5.0"}  # FPL's API may refuse requests without a browser-like User-Agent
with urllib.request.urlopen(urllib.request.Request("https://fantasy.premierleague.com/api/bootstrap-static/", headers=UA), timeout=30) as r:
    fpl = {e["id"]: e for e in json.load(r)["elements"]}

rows = []
for p in FplCat().next_gameweek()["players"]:
    e = fpl.get(p["id"])
    if e and e["status"] == "a" and float(e["selected_by_percent"]) >= 1:
        rows.append((p["xp"] - float(e["ep_next"] or 0), p, e))

rows.sort(key=lambda row: row[0], reverse=True)
print(f"{'player':<16} {'own%':>5} {'FPL Cat xP':>10} {'FPL ep_next':>11}")
for diff, p, e in rows[:10] + rows[-10:]:
    print(f"{p['name']:<16} {e['selected_by_percent']:>5} {p['xp']:>10.2f} {float(e['ep_next'] or 0):>11.1f}")
