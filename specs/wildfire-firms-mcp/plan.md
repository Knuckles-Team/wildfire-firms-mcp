# CONN-WILDFIRE-FIRMS-MCP — Plan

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
  interpolated by the Api; the key is never logged — a failed read names the
  address that failed, never the URL (the GEV line).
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
