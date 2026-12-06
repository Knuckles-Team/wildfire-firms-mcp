# wildfire-firms-mcp

MCP connector for the NASA FIRMS wildfire feeds. The SDK serves everything over MCP:
tools, prompts, skills, ontology resources and the data-source declaration
(`connector://resources`).

    pip install wildfire-firms-mcp
    wildfire-firms-mcp --transport stdio

Settings: `WILDFIRE_FIRMS_BASE_URL` — the NASA FIRMS feed base (e.g.
`https://firms.modaps.eosdis.nasa.gov`) and `FIRMS_MAP_KEY` — the free FIRMS
map key (https://firms.modaps.eosdis.nasa.gov/api/map_key/), resolved from
the SDK credential store; the key rides the FIRMS URL path and is never
logged. The NIFC WFIGS perimeter service is keyless (absolute-URL read).

Each hotspot detection and each incident perimeter becomes one `WildfireEvent`
fact of the medulla geospatial-v1 vocabulary through the declared source
mappings — the connector never re-declares a domain class, models fires as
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
