# Seam: geospatial vocabulary

Bilateral seam with medulla. Rows: `MEDULLA-GEOSPATIAL-R001` (vocabulary), `MEDULLA-GEOSPATIAL-R002` (shapes).

Provider: medulla MEDULLA-GEOSPATIAL-R001
Consumer: wildfire-firms-mcp CONN-WILDFIRE-FIRMS-MCP-R002

## Wire shape

- Each declared source names `WildfireEvent` in its `ontology_class` hint.
- A hotspot record carries `detection_id`, `title`, `latitude`, `longitude` and `acq_date`.
- An incident record carries `incident_id`, `title` and `attr_IncidentSize`.
- The connector never redeclares a domain class.
- The connector declares no `estimate_kind`; the mapping contract's rule 3 requires estimates to say so.

## Refusal codes

- The connector raises no refusal at this seam. Its two hints name `WildfireEvent`.
