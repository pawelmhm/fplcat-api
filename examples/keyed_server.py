"""The keyed endpoints: next 6 gameweeks and the injury list. Needs FPLCAT_API_KEY (FPL Cat Pro,
https://fplcat.com/developers/keys). Server-side only: never put the key in browser or mobile code.

Run: FPLCAT_API_KEY=... python examples/keyed_server.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fplcat import FplCat

fc = FplCat()
six = fc.projections()
print(f"Gameweeks {six['gameweeks']}: top 10 over the six")
for p in six["players"][:10]:
    total = sum(g["xp"] for g in p["gameweeks"])
    print(f"  {p['name']:<16} {p['team']}  {total:5.1f}  " + " ".join(f"{g['xp']:.1f}" for g in p["gameweeks"]))

print("\nInjured or doubtful, most-owned first:")
for p in fc.injuries()["players"][:10]:
    back = p["return"]
    when = f"back ~GW{back.get('gameweek') or back.get('median_gameweek')}" if back else ""
    print(f"  {p['name']:<16} {p['team']}  {p['kind']:<11} {p['ownership']}%  {when}")
