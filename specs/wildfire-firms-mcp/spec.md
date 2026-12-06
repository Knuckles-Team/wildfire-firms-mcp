# CONN-WILDFIRE-FIRMS-MCP — Wildfire FIRMS connector

Owner: wildfire-firms-mcp.

## Outcome

The wildfire connector serves the NASA Fire Information for Resource
Management System (FIRMS) and the National Interagency Fire Center (NIFC)
WFIGS feed surface over MCP: one read tool per public feed operation, and two
declared ingest sources that map each hotspot detection and each incident
perimeter onto the medulla geospatial-v1 `:WildfireEvent` class — so live
wildfire detections and incidents enter the world model through one
vocabulary, with the sources' licences and provenance on the evidence spine,
with the estimates labelled as estimates (detections observed, perimeters
coarse mapped estimates), and with no person as a subject anywhere in the
catalog.

## Caller chain

A caller reads the feeds through the served tools
`wildfire_firms_get_hotspots` and `wildfire_firms_get_incidents`
(`wildfire_firms_mcp/api_client.py`); the SDK serves one tool per `Api`
method and the declared sources (`wildfire_firms_mcp/connector_sources.py`)
through `connector://resources`. The FIRMS MAP_KEY is resolved per read from
the SDK credential store (environment + OpenBao) and interpolated into the
URL path; it is never logged. Ingestion rides the SDK source lifecycle
(SCION-SOURCE-INGEST-R001: bounded extract, durable receipts, checkpoint
advance); the retention window is a governed engine fact (MEDULLA-GEOSPATIAL-
R005) — the connector holds no retention code of its own.

## Cross-repo seams

- Binds the medulla contract `specs/geospatial-world-model/contracts/connector-geospatial-mapping.md`
  (MEDULLA-GEOSPATIAL-R001 vocabulary, MEDULLA-GEOSPATIAL-R002 shapes): the
  streams map onto `:WildfireEvent`; they never re-declare a domain class.
  Rule 3 ("estimates say so") binds the estimate labelling: detections are
  observed satellite estimates, incident perimeters are coarse mapped
  estimates with the method named.
- Binds the scion-sdk contract `specs/scion-source-ingest/contracts/geospatial-live-feed.md`
  (SCION-SOURCE-INGEST-R018): the source declarations and the `ontology_class`
  hints follow the geospatial live-feed family convention; the resolver accepts
  only the twenty geospatial-v1 classes and this connector declares no hint
  outside them.

## Scope

In scope: the feed operations, the source mappings, the prompts, skills and
ontology bookkeeping of the wildfire surface.
Out of scope: server start, tests of SDK behavior, version files, container
rendering and gates (the SDK and pipelines own them); the geospatial
vocabulary itself (medulla); retention enforcement (the engine); the FIRMS
quota and cache policy (the deployment's concern — the connector reads once
per ask); InciWeb narrative content (links only, owned by the incident
information program).

## Why a new spec

No spec in this repository owns the wildfire operations, and no connector
spec owns the NASA FIRMS or NIFC WFIGS feed surface. The geospatial
vocabulary this connector maps onto is owned by medulla (MEDULLA-GEOSPATIAL);
the adapter family convention is owned by scion-sdk
(SCION-SOURCE-INGEST-R018). This spec owns this connector's behavior against
those contracts.
