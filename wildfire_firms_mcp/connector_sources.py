"""Declared data sources: typed data the SDK reads with `load_declaration`.

The wildfire streams map onto the medulla geospatial-v1 vocabulary: each
hotspot detection and each incident perimeter becomes one :WildfireEvent
(MEDULLA-GEOSPATIAL-R001) through the `ontology_class` hints, never by
redeclaring a class here. The Api normalizes both streams before
declaring: hotspot rows keep the FIRMS column names plus the deterministic
detection id, and the WFIGS incident features are lifted onto flat
top-level keys (incident identity, title and the incident's own fields), so
every declared key resolves with the plain top-level lookup the SDK record
machinery uses. The declared fields carry the datatype properties
(geoLatitude/geoLongitude from the detection position, observedAt from the
acquisition date, eventMagnitude from the incident size in acres); the
detection's position materializes at certification time from the record's
coordinates — an edge, never a field, per the mapping contract's rule 4.
Licence terms and provenance ride the evidence spine (:sourceRef/artifacts):
the FIRMS acknowledgement and the NIFC public-domain wording are stated in
the repository README and the spec. Bounded sweeps and durable receipts are
the SDK source lifecycle; the retention window is a governed engine fact.
See CONN-WILDFIRE-FIRMS-MCP-R002 and the binding contracts: medulla
specs/geospatial-world-model/contracts/connector-geospatial-mapping.md and
scion-sdk specs/scion-source-ingest/contracts/geospatial-live-feed.md.
"""

from scion_sdk.ingest.live_declaration import source_meta

SCHEMA_VERSION = 1

SOURCES = (
    source_meta(
        tool="wildfire_firms_get_hotspots",
        source_id="wildfire_firms_hotspots",
        record_type="WildfireEvent",
        records_path="hotspots",
        id_field="detection_id",
        title_field="title",
        ontology_class="WildfireEvent",
        fields={
            "geoLatitude": "latitude",
            "geoLongitude": "longitude",
            "observedAt": "acq_date",
        },
    ),
    source_meta(
        tool="wildfire_firms_get_incidents",
        source_id="wildfire_nifc_incidents",
        record_type="WildfireEvent",
        records_path="incidents",
        id_field="incident_id",
        title_field="title",
        ontology_class="WildfireEvent",
        fields={"eventMagnitude": "attr_IncidentSize"},
    ),
)
