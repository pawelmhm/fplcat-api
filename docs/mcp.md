# FPL Cat MCP server: Fantasy Premier League in ChatGPT, Claude, Cursor and any MCP client

A free, read-only [MCP](https://modelcontextprotocol.io) server with no login. Connect it and your assistant answers
FPL questions with the FPL Cat model's numbers: rate a team, pick a lineup and captain, plan chips, find players,
build a Wildcard or Free Hit squad, check injuries.

- Endpoint: `https://fplcat.com/mcp` (Streamable HTTP, no auth). ChatGPT uses `https://fplcat.com/chatgpt`.
- Server card: https://fplcat.com/.well-known/mcp/server-card.json
- Official MCP Registry: `com.fplcat/fpl-cat`
- Setup guide with screenshots: https://fplcat.com/chatgpt-claude

## Connect

| Client | How |
|---|---|
| Claude (claude.ai or desktop) | Customize > Connectors > Add custom connector, URL `https://fplcat.com/mcp`, Authentication: No sign in |
| ChatGPT (web) | Plugins > Add > Create custom MCP server, Connection URL `https://fplcat.com/chatgpt`, Authentication: No authentication |
| Claude Code | `claude mcp add --transport http fpl-cat https://fplcat.com/mcp` |
| Cursor (`mcp.json`) | `{"mcpServers": {"fpl-cat": {"url": "https://fplcat.com/mcp"}}}` |
| VS Code (`.vscode/mcp.json`) | `{"servers": {"fpl-cat": {"type": "http", "url": "https://fplcat.com/mcp"}}}` |
| Any other client | A remote Streamable HTTP server at `https://fplcat.com/mcp`, no auth headers |

## Without an MCP client

The server is stateless (no initialize or session needed) and answers JSON-RPC over plain HTTP:

```sh
curl -s https://fplcat.com/mcp \
  -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"player_projection","arguments":{"players":["Saka"]}}}'
```

`tools/list` (same call, no params) returns every tool's input schema. Read `structuredContent` for the data and quote
the text summary; keep the link it ends with.

## Tools

| Tool | For questions like |
|---|---|
| `rate_team` | "Rate my FPL team", "who should I transfer out?" |
| `my_team` | "Who should I start?", "should I bench Gordon?" |
| `captain_options` | "Who should I captain?", "Haaland or Saka for captain?" |
| `chip_plan` | "Should I bench boost this week?", "when should I wildcard?" |
| `set_my_team` | "Remember my team 123456" |
| `player_projection` | "How many points will Saka get?", "Saka or Palmer?" |
| `find_players` | "Best midfielders under £7m", "differential forwards under 10% owned" |
| `best_team` | "Best team for £100m", "Free Hit team for GW16" |
| `injuries` | "Arsenal injuries", "who's out this week?" |
| `fixture_difficulty`, `deadline`, `price_changes`, `live_bonus`, `gameweek_review`, `set_piece_takers` | Fixtures, deadlines, price moves, live bonus, gameweek reviews, penalty takers |

Team tools take an FPL team ID (the number after `/entry/` in your FPL Points page address) or all 15 player names.
The current list is always `tools/list`.
