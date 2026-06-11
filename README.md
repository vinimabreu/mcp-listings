# mcp-listings

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-official%20SDK-6E56CF)
![Transport](https://img.shields.io/badge/transport-stdio%20%2B%20Streamable%20HTTP-2EAD33)
![License](https://img.shields.io/badge/License-MIT-green)

An **MCP (Model Context Protocol) server** that exposes a property-listings
dataset to Claude as typed tools. Ask Claude *"what's active in Chandler under
500k"* or *"pull sold comps within 2 miles of this point"* and it calls the
server live, mid-conversation, instead of you pasting data into the chat.

MCP is Anthropic's open protocol for connecting Claude to external data and
tools. This repo is a compact, working example of the pattern that actually
matters in practice: **wrap a data source as a handful of well-typed tools and
let the model call them.** The listings here are synthetic, but the shape is the
real one you would build against an MLS, a CRM, or any REST API.

## Architecture

```
        Claude  (Desktop / claude.ai connector / API)
          |
          |   MCP   (stdio  or  Streamable HTTP)
          v
   mcp-listings server          app/server.py   (official MCP SDK, FastMCP)
          |                      five typed tools
          |   plain function calls
          v
   query layer                  app/data.py     (search, stats, comps, trends)
          |
          v
   data source                  data/listings.json   (synthetic sample)
```

The query layer is pure Python with no network and no API key, so the whole
project runs offline. **Swap `app/data.py` for a real MLS or REST client and the
tool definitions in `app/server.py` do not change.** That separation is the
point: the MCP layer stays thin and stable while the data source underneath can
be anything.

## Tools

| tool | what it does |
|------|--------------|
| `search_listings` | filter by city, zip, price range, property type, status, min beds |
| `get_listing` | look up one listing by MLS id |
| `market_stats` | active inventory, sold count, median list/sold price, avg DOM, list-to-sale ratio |
| `comparable_sales` | sold comps within a radius of a point, closed in the last N months, nearest first |
| `price_trends` | newly listed, sold count, and median sold price per month over the last N months |

The type hints and docstrings on each tool become the JSON schema Claude sees,
which is how the model knows what each tool does and what arguments to pass.

## Setup

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python data/generate.py     # writes the bundled sample dataset (already committed)
```

## Run

```bash
# stdio transport, for Claude Desktop or the MCP Inspector
python -m app.server

# remote Streamable HTTP transport, on 127.0.0.1:8000
MCP_TRANSPORT=http python -m app.server
```

### Connect it to Claude Desktop

Add this to your `claude_desktop_config.json` (use absolute paths):

```json
{
  "mcpServers": {
    "listings": {
      "command": "/abs/path/to/mcp-listings/venv/bin/python",
      "args": ["-m", "app.server"],
      "cwd": "/abs/path/to/mcp-listings"
    }
  }
}
```

Restart Claude Desktop and ask it something like *"use the listings tools to
show me active condos in Phoenix under 450k, then pull the market stats for
85003."*

## Tests

The query layer is covered without needing MCP, a network, or a key:

```bash
python -m tests.test_tools      # or: pytest
```

## Project layout

| path | job |
|------|-----|
| `app/server.py` | the MCP server: five typed tools over the query layer |
| `app/data.py` | search, stats, haversine comps, monthly trends (pure Python) |
| `data/generate.py` | deterministic generator for the sample dataset |
| `data/listings.json` | the bundled synthetic listings |
| `tests/test_tools.py` | query-layer tests |

## Design notes

- **The MCP layer is thin on purpose.** All logic lives in `app/data.py`, so the
  tools are easy to test and the data source is easy to replace.
- **Runs offline and key-free.** The sample dataset and the standard library are
  all you need to run the server and the tests.
- **Two transports.** stdio for a local connection (Claude Desktop, the
  Inspector) and Streamable HTTP when the server needs to live remotely behind
  HTTPS and be reached by a hosted connector.
- **Typed tools, not prose.** Schemas come from the function signatures and
  docstrings, so the model gets precise, structured tool definitions.
