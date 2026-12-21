# FPL Cat API: Fantasy Premier League predicted points API

Predicted points for every Fantasy Premier League (FPL) player, from the [FPL Cat](https://fplcat.com) model, as JSON
or CSV. The next gameweek is **free, with no key, no sign-up and open CORS**. With a key: the next 6 gameweeks, the
model's graded prediction record and injury data with return estimates. Plus a free MCP server for ChatGPT, Claude
and Cursor.

Players are keyed by FPL's own element id, so the numbers join straight onto the official FPL API.

```sh
curl https://fplcat.com/api/v1/projections              # JSON, every player (~670), next gameweek
curl https://fplcat.com/api/v1/projections?format=csv   # the same as CSV
```

```json
{
  "gameweek": 15,
  "deadline": "2026-12-12T13:30:00Z",
  "players": [
    { "id": 411, "name": "Haaland", "team": "MCI", "position": "FWD", "price": 15.8, "status": "a", "fixtures": 1,
      "xp": 5.99, "expected_minutes": 82, "play_chance": 0.97, "start_chance": 0.92,
      "p_return": 0.48, "p_haul": 0.17, "p_blank": 0.52 }
  ]
}
```

- **Full reference** (every endpoint and field, errors, freshness, terms): [docs/api.md](https://github.com/pawelmhm/fplcat-api/blob/main/docs/api.md), also at
  https://fplcat.com/developers/api.md
- **OpenAPI 3.1 spec** (keyed endpoints): [docs/openapi.json](https://github.com/pawelmhm/fplcat-api/blob/main/docs/openapi.json)
- **MCP server** for ChatGPT, Claude, Cursor, VS Code: [docs/mcp.md](https://github.com/pawelmhm/fplcat-api/blob/main/docs/mcp.md)
- **Developer pages:** https://fplcat.com/developers

## Python

```sh
pip install fplcat
```

```python
from fplcat import FplCat

data = FplCat().next_gameweek()          # free, no key
top = sorted(data["players"], key=lambda p: p["xp"], reverse=True)[:10]
for p in top:
    print(p["name"], p["team"], p["xp"])
```

No dependencies (standard library only). With a key (`FPLCAT_API_KEY`), `FplCat().projections()` returns the next 6
gameweeks, `.record(gw=14)` the frozen projections against what happened, `.injuries()` and `.injury_changes(since=…)`
the injury data.

With pandas:

```python
import pandas as pd
df = pd.read_csv("https://fplcat.com/api/v1/projections?format=csv")
df.nlargest(10, "xp")[["name", "team", "price", "xp", "p_haul"]]
```

## JavaScript

```js
const { gameweek, players } = await (await fetch("https://fplcat.com/api/v1/projections")).json();
const top = players.sort((a, b) => b.xp - a.xp).slice(0, 20);
```

Works from the browser (CORS is open) and Node 18+.

## Examples

| File | What it does |
|---|---|
| [examples/top_picks.py](https://github.com/pawelmhm/fplcat-api/blob/main/examples/top_picks.py) | Top 10 projected players per position next gameweek |
| [examples/captain_shortlist_pandas.py](https://github.com/pawelmhm/fplcat-api/blob/main/examples/captain_shortlist_pandas.py) | Captain shortlist, haul chances and value per £m with pandas |
| [examples/join_with_fpl.py](https://github.com/pawelmhm/fplcat-api/blob/main/examples/join_with_fpl.py) | Joins FPL Cat projections onto the official FPL API and compares them with FPL's `ep_next` |
| [examples/keyed_server.py](https://github.com/pawelmhm/fplcat-api/blob/main/examples/keyed_server.py) | 6-gameweek totals and the injury list (needs a key) |
| [examples/fetch.js](https://github.com/pawelmhm/fplcat-api/blob/main/examples/fetch.js) | Top 20 in JavaScript |

## Free vs keyed

| | Free | With a key |
|---|---|---|
| Data | Next gameweek: projected points (`xp`), expected minutes, chance of playing and starting, return / haul / blank chances | Next 6 gameweeks with opponents, a points breakdown (goals, assists, clean sheet, bonus, defensive contributions…) and a 10th-90th percentile range; the graded prediction record; injuries with return estimates; injury changes |
| Auth | None | `Authorization: Bearer <key>`, server-side only |
| Get it | Just call it | [FPL Cat Pro](https://fplcat.com/pro) members make keys at https://fplcat.com/developers/keys. A new account's free one-gameweek Pro trial includes a key |

Organisations (apps, media sites) can ask for a partner licence: hello@fplcat.com.

## How good are the projections?

The FPL Cat model's projections are frozen shortly before every deadline and graded after the matches; the record is
in the API (`/record`) and written up in
[How accurate are FPL predicted points?](https://fplcat.com/blog/fpl-predicted-points-accuracy).
[FPL Bench](https://www.fplbench.com/), which grades public FPL models independently, has had FPL Cat 2nd on its
leaderboard since it added it in GW7 (as of December 2026).

## Questions developers ask

**Is there an API for FPL predicted points?**
Yes: `GET https://fplcat.com/api/v1/projections` returns every player's predicted points for the next gameweek, free
and without a key. A key adds the next 6 gameweeks.

**Does the official Fantasy Premier League API have predicted points?**
FPL's `bootstrap-static` has `ep_this` and `ep_next`, FPL's own rough expected points for one gameweek, with no
minutes or probabilities and nothing further ahead. FPL Cat's projections come from a model built for it (expected
minutes, start chance, goals, assists, clean sheets, bonus, defensive contributions) and are graded every week. The
record endpoint stores `fpl_ep_next` next to the FPL Cat projection, so you can compare them.

**Is there an official FPL API?**
Not a documented one. The game's site uses public JSON endpoints that the community documents, e.g.
`https://fantasy.premierleague.com/api/bootstrap-static/` (players, teams, gameweeks), `element-summary/{id}/`
(a player's fixtures and history), `fixtures/`, `event/{gw}/live/` and `entry/{team_id}/` (a manager's team). They
change between seasons and send no CORS headers. FPL Cat's `id` is the same element id, so you can use both:
[examples/join_with_fpl.py](https://github.com/pawelmhm/fplcat-api/blob/main/examples/join_with_fpl.py).

**How do I get FPL data in Python?**
For predictions, `pip install fplcat` and `FplCat().next_gameweek()`, or
`pandas.read_csv` on the CSV URL. For FPL's own stats, request `bootstrap-static` with `urllib` or `requests` and join
on `id`.

**Can I download FPL predicted points as CSV?**
Yes: https://fplcat.com/api/v1/projections?format=csv (one row per player). The keyed endpoint's CSV has one row per
player and gameweek for 6 gameweeks.

**Is there an FPL MCP server?**
Yes: `https://fplcat.com/mcp`, free, no login, listed in the official MCP Registry as `com.fplcat/fpl-cat`. Setup for
ChatGPT, Claude, Claude Code, Cursor and VS Code: [docs/mcp.md](https://github.com/pawelmhm/fplcat-api/blob/main/docs/mcp.md).

**How often does it update?**
The model runs daily at 04:45 UTC and again when FPL posts team news (about every 30 minutes, every 5 minutes in the
last hour before a deadline). `computed_at` says how fresh the numbers are. Cache and poll every 5 to 15 minutes at
most.

## Using the numbers

Personal use, research and benchmarking are welcome. Wherever the public can see the numbers (a website, an app, a
post), credit them as **"Projections: FPL Cat model"** with a normal, visible link to https://fplcat.com. Don't resell
the raw data or share a key. Full rules: [docs/api.md](https://github.com/pawelmhm/fplcat-api/blob/main/docs/api.md#rules-terms-of-use) and https://fplcat.com/terms.

The code in this repository is MIT licensed. FPL Cat is an independent fan project, not affiliated with the Premier
League; player names, prices and statuses are FPL's data. Questions and requests: hello@fplcat.com.
