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
the SDK credential store and interpolated into the
URL path; it is never logged. Ingestion rides the SDK source lifecycle
(SCION-SOURCE-INGEST-R001: bounded extract, durable receipts, checkpoint
advance); the retention window is a governed engine fact (MEDULLA-GEOSPATIAL-
R005) — the connector holds no retention code of its own.

## Cross-repo seams

- Binds the medulla contract `specs/geospatial-world-model/contracts/connector-geospatial-mapping.md`
  (MEDULLA-GEOSPATIAL-R001 vocabulary, MEDULLA-GEOSPATIAL-R002 shapes): the
  streams map onto `:WildfireEvent`; they never redeclare a domain class.
  Rule 3 ("estimates say so") binds the estimate labelling: detections are
  observed satellite estimates, incident perimeters are coarse mapped
  estimates with the method named.
- Binds the scion-sdk contract `specs/scion-source-ingest/contracts/geospatial-live-feed.md`
  (SCION-SOURCE-INGEST-R018): the source declarations and the `ontology_class`
  hints follow the geospatial live-feed family convention; this connector declares no hint
  outside the geospatial-v1 classes.

## Scope

In scope: the feed operations, the source mappings, the prompts, skills and
ontology bookkeeping of the wildfire surface.
Out of scope: server start, tests of SDK behavior, version files, container
rendering and gates (the SDK and pipelines own them); the geospatial
vocabulary itself (medulla); retention enforcement (the engine); the FIRMS
quota and cache policy (the deployment's concern — the connector reads once
per ask).

## Why a new spec

No spec in this repository owns the wildfire operations, and no connector
spec owns the NASA FIRMS or NIFC WFIGS feed surface. The geospatial
vocabulary this connector maps onto is owned by medulla (MEDULLA-GEOSPATIAL);
the adapter family convention is owned by scion-sdk
(SCION-SOURCE-INGEST-R018). This spec owns this connector's behavior against
those contracts.

## User Scenarios & Testing

### User Story 1 - Read wildfire feeds (Priority: P1)

An operator reads satellite hotspot detections for an area and the current incident perimeters. The reads give situational awareness without a person as a subject.

**Acceptance Scenarios**:

1. **Given** a valid source, centre point, span and day range, **When** the hotspot read runs, **Then** the reply holds flat detection records under `hotspots`.
2. **Given** the incident read, **When** it runs, **Then** the reply holds flat incident records under `incidents`.
3. **Given** a source name outside the FIRMS set, **When** the hotspot read runs, **Then** it refuses before any request.

### User Story 2 - Ingest events into the world model (Priority: P1)

The ingest sweep maps each detection and each perimeter onto the geospatial `WildfireEvent` class. Estimates stay labelled as estimates.

**Acceptance Scenarios**:

1. **Given** the declared sources, **When** the SDK loads them, **Then** both map onto `WildfireEvent` by hint.
2. **Given** the connector ontology, **When** the SDK serves it, **Then** it holds lifecycle bookkeeping only.

### User Story 3 - Keep people out of the catalog (Priority: P2)

A steward checks that no stream, field or class names a natural person as a subject.

**Acceptance Scenarios**:

1. **Given** the declared sources, locations and ontology, **When** the boundary test runs, **Then** no person class appears.

### Edge Cases

- A non-CSV FIRMS body refuses instead of returning an empty record list.
- A transport failure refuses without the MAP_KEY in the message.
- A missing MAP_KEY resolver refuses before any request.
- A hotspot row or incident feature without an identity is skipped.
- A WFIGS reply without a feature list raises a type error.

## Requirements

- **FR-001**: The connector serves the hotspot and incident reads with the guards above. Rows: `CONN-WILDFIRE-FIRMS-MCP-R001`.
- **FR-002**: The declared sources map onto `WildfireEvent`. Rows: `CONN-WILDFIRE-FIRMS-MCP-R002`.
- **FR-003**: The ontology holds lifecycle bookkeeping only. Rows: `CONN-WILDFIRE-FIRMS-MCP-R003`.
- **FR-004**: No stream names a person as a subject. Rows: `CONN-WILDFIRE-FIRMS-MCP-R004`.

## Success Criteria

- **SC-001**: Every guard test in the connector suite passes offline. Rows: `CONN-WILDFIRE-FIRMS-MCP-R001`.
- **SC-002**: Both declared sources resolve to `WildfireEvent`. Rows: `CONN-WILDFIRE-FIRMS-MCP-R002`.

## Assumptions

- The FIRMS MAP_KEY resolves from the SDK credential store at read time.
- The NIFC WFIGS service stays public and keyless.
- The engine labels `estimate_kind` at certification; the connector declares none.
