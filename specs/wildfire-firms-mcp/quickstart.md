# CONN-WILDFIRE-FIRMS-MCP quickstart

Run the proof from a fresh checkout after `uv sync --locked --extra test`:

- `uv run pytest tests/test_api_client.py -q` — the full connector suite; no live-network dependency
- `uv run pytest tests/test_api_client.py::test_hotspots_query_the_firms_csv_endpoint -q` — the served hotspot read

The served scenario calls `Api.get_hotspots` over a mocked client and checks the area-CSV path.
The mapping scenario loads `SOURCES` and checks both sources map onto `WildfireEvent`.
