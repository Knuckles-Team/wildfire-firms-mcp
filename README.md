# wildfire-firms-mcp

![PyPI - Version](https://img.shields.io/pypi/v/wildfire-firms-mcp)
![PyPI - License](https://img.shields.io/pypi/l/wildfire-firms-mcp)
![GitHub last commit](https://img.shields.io/github/last-commit/Knuckles-Team/wildfire-firms-mcp)

> MCP connector for the NASA FIRMS wildfire feeds.

## Overview

The SDK serves everything over MCP: tools, prompts, skills, ontology resources and the data-source declaration (`connector://resources`).

Each hotspot detection and each incident perimeter becomes one `WildfireEvent`
fact of the medulla geospatial-v1 vocabulary through the declared source
mappings — the connector never redeclares a domain class, models fires as
events only (never people), and leaves bounded sweeps, durable receipts and
the retention window to the SDK and the engine. Hotspot detections are
satellite estimates (estimate kind observed); incident perimeters are coarse
mapped estimates (estimate kind estimated, the method named in the spec). See
`specs/wildfire-firms-mcp/`.

## Data licences

- NASA FIRMS (CC0 / U.S. public domain): "We acknowledge the use of data
  and/or imagery from NASA's Fire Information for Resource Management System
  (FIRMS) (https://earthdata.nasa.gov/firms), part of NASA's Earth Observing
  System Data and Information System (EOSDIS)."
- NIFC WFIGS (U.S. public domain, interagency wildland-fire data published
  through the NIFC Open Data portal): "Wildfire perimeters: National
  Interagency Fire Center (WFIGS)".

## Tools

The SDK serves one tool per `Api` method of `wildfire_firms_mcp/api_client.py`, named `<prefix>_<method>`. Every tool is read-only.

| Tool | What it does |
|---|---|
| `wildfire_firms_get_hotspots` | GET /api/area/csv/{MAP_KEY}/{source}/{area}/{days}: FIRMS hotspot detections. |
| `wildfire_firms_get_incidents` | GET the NIFC WFIGS current-perimeters feature service: incident records. |

## Data sources

Declared in `wildfire_firms_mcp/connector_sources.py` and served as `connector://resources`.

| Source | Tool | Record type |
|---|---|---|
| `wildfire_firms_hotspots` | `wildfire_firms_get_hotspots` | `WildfireEvent` |
| `wildfire_nifc_incidents` | `wildfire_firms_get_incidents` | `WildfireEvent` |

## Installation

```bash
pip install wildfire-firms-mcp
wildfire-firms-mcp --transport stdio
```

For HTTP, `wildfire-firms-mcp --transport streamable-http --host 0.0.0.0 --port 8000`. The connector is also published as a container image by the shared release pipeline.

## Configuration

| Variable | Kind |
|---|---|
| `WILDFIRE_FIRMS_BASE_URL` | Endpoint |
| `FIRMS_MAP_KEY` | Credential (server-side only) |

`WILDFIRE_FIRMS_BASE_URL` — the NASA FIRMS feed base (e.g.
`https://firms.modaps.eosdis.nasa.gov`) and `FIRMS_MAP_KEY` — the free FIRMS
map key (https://firms.modaps.eosdis.nasa.gov/api/map_key/), resolved from
the SDK credential store; the key rides the FIRMS URL path and is never
logged. The NIFC WFIGS perimeter service is keyless (absolute-URL read).

Transport, auth, TLS profile, retries and credential rotation are SDK components; see the scion-sdk documentation for the inherited `SCION_*` and `MCP_*` variables.

## Specifications

Every behavior is a row in `specs/wildfire-firms-mcp/` with a bound test (`specs/README.md` indexes the specs). Status is computed, never written.

## Development

```bash
uv sync --all-extras
uv run pytest
pre-commit run --all-files
```

`AGENTS.md` holds the contributor guidance, the spec-driven flow and the release steps (bump first, tag last).

## License

MIT. See `LICENSE`.
