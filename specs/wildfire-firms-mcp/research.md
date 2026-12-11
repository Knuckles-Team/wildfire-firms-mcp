# CONN-WILDFIRE-FIRMS-MCP — Research

Governing spec: [spec.md](spec.md). Plan: [plan.md](plan.md).

## Grounding

- Caller: the fleet agent reaches the served tools through the SDK `Connector` at `wildfire_firms_mcp/__init__.py:8`.
- Entry point: `wildfire_firms_mcp/api_client.py:172` (`Api.get_hotspots`) and `wildfire_firms_mcp/api_client.py:224` (`Api.get_incidents`).
- Entry point: the console script and the `scion_sdk.connector` entry point in `pyproject.toml:21` and `pyproject.toml:25`.
- Client factory: `wildfire_firms_mcp/auth.py:18` builds the SDK client with `NoAuth` (line 20) over `WILDFIRE_FIRMS_BASE_URL`.
- Data store: none. The key resolver `firms_map_key` at `wildfire_firms_mcp/auth.py:29` reads `FIRMS_MAP_KEY` through the SDK credential resolution.
- Contract: `wildfire_firms_mcp/connector_contracts.py:23` declares the tool-use contract and the refusal codes `UNKNOWN_FIRMS_SOURCE`, `OUT_OF_RANGE_QUERY` and `NO_MAP_KEY`.
- Contract: `wildfire_firms_mcp/connector_contracts.py:65` declares both data locations.
- Contract: `wildfire_firms_mcp/connector_sources.py:29` declares the two sources.
- Ontology: `wildfire_firms_mcp/ontology/wildfire-firms.ttl:1` holds `WildfireFirmsSyncRun`.
- Tests: `tests/test_api_client.py:80` to `tests/test_api_client.py:294`.
- SDK error path: `Api` methods run in `scion_sdk/mcp/_method_invoke.py:136` with no exception handling. The middleware at `scion_sdk/mcp/middleware.py:125` keeps three kinds of error as they are (`scion_sdk/mcp/middleware.py:59`). They are an error with an integer `code` and string `reason`, a `PermissionError` and a `ToolError`. A plain `ValueError` or `TypeError` reaches the FastMCP handler (`fastmcp/server/middleware/error_handling.py:105`). The caller then sees JSON-RPC error -32602 `Invalid params` with the exception text. No code under `scion_sdk/mcp/` reads `ToolStep.refusals`. The `Refusal` entries only feed the contracts graph (`scion_sdk/surface_contracts/__init__.py:335`).
- Existing row: `CONN-WILDFIRE-FIRMS-MCP-R001`, `CONN-WILDFIRE-FIRMS-MCP-R002`, `CONN-WILDFIRE-FIRMS-MCP-R003`, `CONN-WILDFIRE-FIRMS-MCP-R004`.
- Cross-repo row: `MEDULLA-GEOSPATIAL-R001` (vocabulary), `MEDULLA-GEOSPATIAL-R002` (shapes) and `MEDULLA-GEOSPATIAL-R005` (retention window).
- Cross-repo row: `SCION-SOURCE-INGEST-R001` (source lifecycle) and `SCION-SOURCE-INGEST-R018` (live-feed convention).

## Assumptions

- A-1: The FIRMS area-CSV path embeds the MAP_KEY. Status: resolved-by-fact `wildfire_firms_mcp/api_client.py:63`. Decision: the Api interpolates the key per read.
- A-2: The SDK header-or-query key placement cannot express a path key. Status: decided D-1. Decision: use `NoAuth` and resolve the key in the Api.
- A-3: The WFIGS service is keyless. Status: resolved-by-fact `wildfire_firms_mcp/api_client.py:67`. Decision: no credential for incidents.
- A-4: The SDK record machinery reads the declared id as a top-level key. Status: decided D-2. Decision: the Api lifts incident fields onto flat keys before declaring.
- A-5: The engine labels `estimate_kind` at certification. Status: decided D-3. Decision: the connector declares no `estimate_kind`.
- A-6: Retention is an engine fact. Status: resolved-by-fact `MEDULLA-GEOSPATIAL-R005`. Decision: the connector holds no retention code.

## Gap sweep

- crud: `CONN-WILDFIRE-FIRMS-MCP-R001` (read only; the surface has no write or delete path)
- consumers: `CONN-WILDFIRE-FIRMS-MCP-R002` (the ingest sweep and fleet agents)
- config: `CONN-WILDFIRE-FIRMS-MCP-R001` (`WILDFIRE_FIRMS_BASE_URL` and `FIRMS_MAP_KEY`)
- docs: n/a: the README and packaged skills describe the surface; the rows add no new doc surface
- observability: n/a: the connector emits no trace events of its own; the SDK serve path owns them
- security-privacy: `CONN-WILDFIRE-FIRMS-MCP-R004` (no person as a subject) and `CONN-WILDFIRE-FIRMS-MCP-R001` (key-free refusals)
- performance: `CONN-WILDFIRE-FIRMS-MCP-R001` (range checks refuse before any request)
- deploy: n/a: the SDK and pipelines own the container and release rendering
- non-goals: n/a: the spec Scope section lists server start, retention, quota and cache policy as out of scope

## Contradictions

- same-repo: none found against the rows of this repository
- cross-repo-index: none found; the cross-repo index is absent locally, so the cited rows were not machine-checked
- constitution: none found
- ecosystem-boundaries: none found; the connector depends on `scion-sdk` only and owns one external system
- C-1: The row text says anything outside the ranges refuses "with a typed reason", yet the Api raises `ValueError`. Resolution: decided D-4. The codes live in the contract refusals at `wildfire_firms_mcp/connector_contracts.py:33`, and the SDK does not map them onto the raised error.
- C-3: The contract declares `NO_MAP_KEY` for an unconfigured key, but `get_client` always passes `firms_map_key`, which raises a `RuntimeError` subclass for a missing value. Resolution: decided D-6.
- C-2: The non-CSV, HTTP-status and transport refusals have no declared code in the contract. Resolution: decided D-5. The rows list only the three declared codes; a contract change would add the rest.

## Decisions

- D-1: The Api resolves the MAP_KEY itself and the client uses `NoAuth`, because the key rides the URL path.
- D-2: The Api lifts incident fields onto flat keys before declaring.
- D-3: The connector declares no `estimate_kind`; the mapping contract states the labelling.
- D-4: The contract codes document the refusals. The wire carries -32602 `Invalid params` with the `ValueError` text. Mapping codes onto errors belongs to scion-sdk. (Superseded by CONN-WILDFIRE-FIRMS-MCP-R005: SDK 0.16 ships `RefusalError`, so the declared `UNKNOWN_FIRMS_SOURCE` and `OUT_OF_RANGE_QUERY` refusals now ride the typed-refusal exception and carry their codes. The `NO_MAP_KEY` gap of D-6 is unchanged: an unset key still raises `CredentialUnavailableError`.)
- D-5: The rows list only the three declared codes. The non-CSV, HTTP-status and transport refusals have no code.
- D-6: An unset `FIRMS_MAP_KEY` raises `CredentialUnavailableError`, which the caller sees as an internal error. This spec records the gap and adds no code.
- D-7: The cross-repo rows stay cited as written. The `contract-coverage` gate and the cross-repo index check them once the index is available.

## Alternatives

- One tool per FIRMS sensor. Rejected: the source is a parameter of one area-CSV operation.
- Resolve the MAP_KEY through the SDK `ApiKey` header or query placement. Rejected: FIRMS needs the key in the path.
- Let the SDK parse CSV and ArcGIS GeoJSON. Rejected: the record machinery reads flat top-level ids only.
- Declare `estimate_kind` in the connector. Rejected: the engine labels estimates at certification.
- Add retention code to the connector. Rejected: the window is a governed engine fact.

## Review

- Author: connector author agent
- Reviewer: independent reviewer agent
- R-1: C-1 claimed the SDK serve path maps contract codes onto raised errors. It does not, and the three codes reach the caller as -32602 `Invalid params`. Closed by: decided D-4
- R-2: `NO_MAP_KEY` is unreachable as declared. The `ValueError` for a missing resolver needs an `Api` built without one, and no test builds it. An unset key raises `CredentialUnavailableError`, served as -32603 `Internal error`. Closed by: decided D-6
- R-3: Grounding cited `__init__.py`, `auth.py` and `pyproject.toml` at wrong lines; all are corrected. Closed by: CONN-WILDFIRE-FIRMS-MCP-R001
- R-4: `requirements.md` and `spec.md` named the NIFC Open Data portal, InciWeb and an OpenBao store; no code or test backs them, so they are removed. Closed by: CONN-WILDFIRE-FIRMS-MCP-R002
- R-5: The rows said a failed read names the failing address; the code message names neither address nor URL. Closed by: CONN-WILDFIRE-FIRMS-MCP-R001
- R-6: `spec.md` stated that a resolver accepts twenty classes; the installed scion-sdk has no such module. The text is removed. Closed by: CONN-WILDFIRE-FIRMS-MCP-R002
R-7: The cited cross-repo rows `MEDULLA-GEOSPATIAL-*` and `SCION-SOURCE-INGEST-*` are absent from the local medulla and scion-sdk spec trees, and the installed scion-sdk has no `geospatial` module. Closed by: decided D-7
