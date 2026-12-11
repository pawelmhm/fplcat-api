"""Top 10 projected players next gameweek, per position. Free, no key, standard library only.

Run: python examples/top_picks.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # run from a clone without installing
from fplcat import FplCat

data = FplCat().next_gameweek()
print(f"Gameweek {data['gameweek']}, deadline {data['deadline']} (computed {data['computed_at']})\n")
for position in ("GKP", "DEF", "MID", "FWD"):
    players = sorted((p for p in data["players"] if p["position"] == position), key=lambda p: p["xp"], reverse=True)
    print(position)
    for p in players[:10]:
        print(f"  {p['name']:<16} {p['team']}  £{p['price']:>4.1f}m  xP {p['xp']:>4.2f}  starts {p['start_chance'] or 0:.0%}")
    print()
print("Projections: FPL Cat model (https://fplcat.com)")
