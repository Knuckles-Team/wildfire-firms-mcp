# CONN-WILDFIRE-FIRMS-MCP — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).
Component: Connector
Code: ../../wildfire_firms_mcp/api_client.py ../../wildfire_firms_mcp/connector_sources.py ../../wildfire_firms_mcp/auth.py ../../tests/

## Summary

The connector serves two read-only tools over two public feeds: NASA FIRMS hotspot detections and NIFC WFIGS incident perimeters. Two declared sources map the records onto the geospatial `WildfireEvent` class. The live caller is a fleet agent reaching the server through arbora. The runtime owner is `scion-sdk`, whose `Connector`, `client_factory` and `source_meta` this package reuses.

## Technical Context

- **Language/Version**: Python 3.12 to 3.14
- **Primary Dependencies**: `scion-sdk[mcp]>=0.15.1,<0.16`
- **Storage**: N/A; the connector stores nothing and holds no retention code
- **Testing**: pytest with mocked clients in `tests/test_api_client.py`; the SDK pytest plugin
- **Target Platform**: Linux containers (fleet pipeline images)
- **Project Type**: connector (MCP server)
- **Performance Goals**: one read per ask; range checks refuse before any request
- **Constraints**: the MAP_KEY never appears in a log or refusal message
- **Scale/Scope**: 2 served tools, 2 declared sources, 1 bookkeeping ontology

## Constitution Check

- One owner per concept: pass. The connector owns the two feed reads and their source mappings only.
- Connectors depend on the SDK and are called through the gateway: pass. The only dependency is `scion-sdk`.
- No ratchets: pass. The rows add no suppression.

## Project Structure

```text
wildfire_firms_mcp/__init__.py            existing  Connector declaration
wildfire_firms_mcp/api_client.py          existing  Api: get_hotspots, get_incidents, CSV and feature normalization
wildfire_firms_mcp/auth.py                existing  SDK client factory and MAP_KEY resolver
wildfire_firms_mcp/connector_contracts.py existing  tool-use contracts and refusal codes
wildfire_firms_mcp/connector_sources.py   existing  declared sources
wildfire_firms_mcp/ontology/              existing  bookkeeping ontology
wildfire_firms_mcp/prompts/               existing  operator and steward prompts
wildfire_firms_mcp/skills/                existing  packaged skills
tests/test_api_client.py                  existing  offline suite
```

## Phase 0: Research

No unknowns remain. [research.md](research.md) grounds each caller, contract and cross-repo row and closes each assumption.

## Phase 1: Design

- **Owner:** wildfire-firms-mcp owns every row. `scion-sdk` owns the runtime and ingest lifecycle. medulla owns the geospatial vocabulary.
- **Cohesion:** one `Api` class with one method per feed. Pure helper functions normalize CSV rows and features.
- **Dependency direction:** the package depends on `scion-sdk` only.
- **Interface depth:** None. The served surface reuses the SDK `Connector`; no extra abstraction layer is added.
- **Special cases:** a non-CSV FIRMS body refuses. A transport failure refuses without the key.
- **State:** none. The MAP_KEY resolves per read.
- **Environment:** Python 3.12 to 3.14; tests use mocked clients.

## Phase 2: Task approach

`tasks.md` holds one task line per requirement row. The read tools come first, then the source mappings, the ontology and the ethics boundary.

## Complexity Tracking

None. The constitution check passed; no row adds a suppression or an exception.

## Build contract

The repository pre-commit hooks apply: ruff, `connector-standard`, `secrets`, `spec` and the fast tests. The offline suite has no live-network dependency. Each row has a bound test that exists and runs.

## Production caller chain

1. A fleet agent reaches the `wildfire-firms-mcp` server through arbora over MCP.
2. The `Connector` in `wildfire_firms_mcp/__init__.py` registers one tool per `Api` method.
3. The tool calls `Api.get_hotspots` or `Api.get_incidents`, which shape the request and normalize the reply.
4. The effect boundary is the read-only public feed response.

## Cross-repo seams

- medulla `MEDULLA-GEOSPATIAL-R001` and `MEDULLA-GEOSPATIAL-R002`: the geospatial vocabulary and shapes the sources map onto.
- scion-sdk `SCION-SOURCE-INGEST-R001` and `SCION-SOURCE-INGEST-R018`: the source lifecycle and the live-feed convention.


## Architecture

`wildfire_firms_mcp/api_client.py` holds one method per wildfire feed
operation with the FIRMS source-name guard, the coordinate/span/day-range
range-checks, the path-embedded MAP_KEY (resolved per read from the SDK
credential store, never logged) and the CSV normalization (flat records
built in the Api before declaring). `wildfire_firms_mcp/auth.py` builds
the client from SDK components (`NoAuth` — the FIRMS key rides the URL path,
a placement the header-or-query `ApiKey` cannot express; the WFIGS service
is keyless). The SDK `Connector` and `run` entry serve one tool per method,
the prompts, skills, ontology resources and the source declarations.

## Interfaces

Entry point `scion_sdk.connector`: `wildfire-firms-mcp = "wildfire_firms_mcp:connector"`.
Settings: `WILDFIRE_FIRMS_BASE_URL`, `FIRMS_MAP_KEY`. Tools:
`wildfire_firms_get_hotspots`, `wildfire_firms_get_incidents`. Sources:
`wildfire_firms_hotspots` and `wildfire_nifc_incidents`, both →
`WildfireEvent` (geospatial-v1).

## Reuse

Auth, TLS, delegation and retries: `scion_sdk.auth.client_factory`; the
bounded credential resolution: `scion_sdk.credentials.resolution`. Paging and
bounded extract: the SDK source lifecycle. The geospatial vocabulary and its
shapes: medulla geospatial-v1 (MEDULLA-GEOSPATIAL-R001/R002). The adapter
family convention: scion-sdk SCION-SOURCE-INGEST-R018/R018.1.

## Decisions

- One read tool per feed operation, not one tool per sensor or incident: the
  source and the window are parameters of the one area-CSV operation (never
  a dispatch tool).
- The FIRMS MAP_KEY rides the URL path (`/api/area/csv/<KEY>/<SOURCE>/<AREA>/
  <DAYS>`), a placement the SDK's header-or-query `ApiKey` cannot express:
  the key is resolved per read from the SDK credential store and
  interpolated by the Api; the key is never logged — a failed read omits the
  URL from its message.
- The area is a bounding box: the tool takes a centre point plus a span in
  degrees (FIRMS expects `west,south,east,north`, not centre/radius) and the
  Api computes the box, clamped at the poles.
- Forecast detections are normalized in the Api (the family pattern
  normalizes before declaring): the served records keep the FIRMS column
  names plus the deterministic detection id, so the source declaration maps
  them onto geospatial properties without the SDK parsing CSV.
- Estimate labelling lives in the spec, not the code: detections are
  observed satellite estimates, incident perimeters are coarse mapped
  estimates with the method named (the contract's rule 3); the engine labels
  the `estimate_kind` at certification.
- Absolute URLs are used as-is when a base URL is set (httpx): the WFIGS
  service is documented as an absolute-URL read in the Api docstring.
- No retention code: the window fact is governed engine-side (R005).
- The WFIGS service is keyless: no secret in source or config; the FIRMS key
  is a deployment setting resolved through the SDK credential store.
