"""What the wildfire surface declares: tool use, links, data locations and roles.

The SDK serves these as the `ontology://` contracts resource and answers "how
do I do task X" from them. Every tool is called by a step and named by a link.
The locations hold the medulla geospatial-v1 class the streams map onto
(:WildfireEvent for both the hotspot detections and the incident perimeters;
MEDULLA-GEOSPATIAL-R001); the connector's own ontology declares only its
sync-lifecycle bookkeeping (CONN-WILDFIRE-FIRMS-MCP-R003). The hotspot stream
holds satellite estimates (estimate kind observed) and the incident stream
coarse mapped perimeters (estimate kind estimated, the method named in the
spec) — the contract's rule 3, "estimates say so".
"""

from scion_sdk.surface_contracts import (
    BusinessRole,
    DataLocation,
    Refusal,
    SurfaceLink,
    ToolStep,
    ToolUseContract,
)

CONTRACTS = (
    ToolUseContract(
        "read-wildfire-feed",
        (
            ToolStep(
                "wildfire_firms_get_hotspots",
                params=("source", "latitude", "longitude", "span_degrees", "days"),
                result=("hotspots",),
                refusals=(
                    Refusal(
                        "UNKNOWN_FIRMS_SOURCE",
                        "the source name is outside the FIRMS source set",
                    ),
                    Refusal(
                        "OUT_OF_RANGE_QUERY",
                        "the coordinates, the span or the day range is outside its valid range",
                    ),
                    Refusal(
                        "NO_MAP_KEY",
                        "no FIRMS MAP_KEY is configured in the SDK credential store",
                    ),
                ),
            ),
            ToolStep(
                "wildfire_firms_get_incidents",
                params=(),
                result=("features",),
            ),
        ),
    ),
)
LINKS = (
    SurfaceLink(
        "read-wildfire-feed",
        tools=(
            "wildfire_firms_get_hotspots",
            "wildfire_firms_get_incidents",
        ),
        prompts=("wildfire-firms-operator", "wildfire-firms-steward"),
        skills=("wildfire-firms-operations",),
    ),
)
LOCATIONS = (
    DataLocation(
        "wildfire_firms_hotspots",
        ("WildfireEvent",),
        "WILDFIRE_FIRMS_BASE_URL",
        "wildfire_firms_get_hotspots",
        federation_key="detection_id",
    ),
    DataLocation(
        "wildfire_nifc_incidents",
        ("WildfireEvent",),
        "https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/"
        "WFIGS_Interagency_Perimeters_Current/FeatureServer/0",
        "wildfire_firms_get_incidents",
        federation_key="properties.attr_UniqueFireIdentifier",
    ),
)
ROLES = (BusinessRole("steward", tasks=("read-wildfire-feed",)),)
