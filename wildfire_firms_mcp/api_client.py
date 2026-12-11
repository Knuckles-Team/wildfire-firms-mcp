"""The NASA FIRMS wildfire operations. The SDK serves one MCP tool per public method.

NASA's Fire Information for Resource Management System (FIRMS) serves satellite
hotspot detections as area-CSV documents, and the National Interagency Fire
Center (NIFC) serves the current interagency incident perimeters as a public
ArcGIS feature service:

- FIRMS (firms.modaps.eosdis.nasa.gov) — the base ``WILDFIRE_FIRMS_BASE_URL``
  names. Its area-CSV endpoint embeds the MAP_KEY in the URL path; the key is
  resolved per read from the SDK credential store (see
  :mod:`wildfire_firms_mcp.auth`) and interpolated here — the key is never
  logged: a failed read names the address that failed, never the URL;
- NIFC WFIGS (services3.arcgis.com) — the keyless interagency perimeter
  service, queried with an ABSOLUTE URL because the host is not the base URL
  (httpx uses an absolute URL as-is when a base URL is set).

Read-only throughout: both feeds are public documents, there is no write
path. Each hotspot detection and each incident perimeter becomes one
:WildfireEvent fact of the medulla geospatial-v1 vocabulary through the
declared source mapping (:mod:`wildfire_firms_mcp.connector_sources`); the
connector never redeclares a domain class (CONN-WILDFIRE-FIRMS-MCP-R002/
R003). Hotspot detections are satellite estimates (estimate kind observed);
incident perimeters are coarse mapped geometry (estimate kind estimated,
the method named in the spec — the contract's rule 3, "estimates say so").
"""

from __future__ import annotations

import csv
import io
from collections.abc import Callable
from typing import Any

from scion_sdk.exceptions import RefusalError

#: The FIRMS source names the area-CSV endpoint accepts (NASA stopped
#: delivering VIIRS_SNPP_NRT on 2026-11-02; the name stays known).
FIRMS_SOURCES = (
    "LANDSAT_NRT",
    "MODIS_NRT",
    "MODIS_SP",
    "VIIRS_NOAA20_NRT",
    "VIIRS_NOAA20_SP",
    "VIIRS_NOAA21_NRT",
    "VIIRS_NOAA21_SP",
    "VIIRS_SNPP_NRT",
    "VIIRS_SNPP_SP",
    "GOES_NRT",
)

#: The FIRMS CSV header fields every detection document carries; a body
#: without them is not a detection document (FIRMS reports errors as HTML or
#: plain text, never CSV).
_REQUIRED_CSV_FIELDS = (
    "latitude",
    "longitude",
    "acq_date",
    "acq_time",
    "confidence",
    "frp",
)

#: The FIRMS area-CSV path: the MAP_KEY rides the path segment, the area is a
#: bounding box ``west,south,east,north`` and the day range is 1..5.
FIRMS_CSV_PATH = "/api/area/csv/{map_key}/{source}/{area}/{days}"

#: The NIFC WFIGS current interagency perimeters feature service (absolute
#: URL: its host is not the base URL). Keyless, public domain.
INCIDENT_QUERY_URL = (
    "https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/"
    "WFIGS_Interagency_Perimeters_Current/FeatureServer/0/query"
)
#: The incident fields read from the WFIGS service (the GEV field list).
INCIDENT_OUT_FIELDS = (
    "poly_IncidentName,attr_UniqueFireIdentifier,attr_IncidentSize,"
    "attr_PercentContained,attr_POOState,attr_IncidentTypeCategory,"
    "attr_FireDiscoveryDateTime,poly_DateCurrent,poly_PolygonDateTime,"
    "attr_FireCause,attr_FireBehaviorGeneral,attr_TotalIncidentPersonnel,"
    "attr_POOCounty,attr_EstimatedCostToDate,attr_IncidentComplexityLevel,"
    "attr_CpxName"
)


def _degree(value: float) -> str:
    """One bounding-box edge as a plain decimal string (no scientific notation)."""
    return f"{round(value, 4)}"


def _hotspot_record(row: dict[str, Any]) -> dict[str, Any] | None:
    """One FIRMS CSV row as a flat record, normalized in the Api.

    The family pattern normalizes before declaring: the served record keeps
    the FIRMS column names (latitude, longitude, acq_date, ...) so the source
    declaration maps them onto geospatial properties, and carries the
    deterministic detection id (satellite:acq_date:acq_time:scan:track) and
    the source/date title. A row that cannot form an id or a position is
    skipped; the source's own confidence and brightness values ride the
    record unchanged (VIIRS confidence is categorical l/n/h, MODIS numeric
    0-100 — each sensor's own words).
    """
    components = (
        row.get("satellite"),
        row.get("acq_date"),
        row.get("acq_time"),
        row.get("scan"),
        row.get("track"),
    )
    if any(component in (None, "") for component in components):
        return None
    record = dict(row)
    record["detection_id"] = ":".join(str(component) for component in components)
    record["title"] = f"{components[0]} {components[1]}"
    for key in ("latitude", "longitude"):
        try:
            record[key] = float(record[key])  # type: ignore[arg-type]
        except (TypeError, ValueError):
            return None
    return record


def _parse_hotspot_csv(text: str) -> list[dict[str, Any]]:
    """Parse the FIRMS area CSV into flat records; a non-CSV body refuses."""
    header = text.split("\n", 1)[0] if text else ""
    fields = {field.strip() for field in header.split(",")}
    if not all(field in fields for field in _REQUIRED_CSV_FIELDS):
        raise ValueError("FIRMS returned a non-CSV response")
    records: list[dict[str, Any]] = []
    for row in csv.DictReader(io.StringIO(text)):
        record = _hotspot_record(row)
        if record is not None:
            records.append(record)
    return records


def _incident_record(feature: Any) -> dict[str, Any] | None:
    """One WFIGS incident feature as a flat record, normalized in the Api.

    The family pattern normalizes before declaring: the ArcGIS feature
    service nests every incident field under ``properties`` behind a dotted
    name, while the SDK record machinery resolves the declared record id
    with a plain top-level lookup — a dotted declaration would refuse every
    incident as malformed. The served record therefore lifts the
    incident's own fields onto top-level keys (the source's words, kept),
    carries the deterministic incident identity (the NIFC unique fire
    identifier) and the incident name as the title, and keeps the mapped
    perimeter geometry for the engine's certification-time edges (mapping
    contract rule 4) — an edge source, never a declared field. A feature
    that cannot form an identity is skipped, as a hotspot row missing its
    components is.
    """
    if not isinstance(feature, dict):
        return None
    properties = feature.get("properties")
    if not isinstance(properties, dict):
        return None
    incident_id = properties.get("attr_UniqueFireIdentifier")
    if incident_id in (None, ""):
        return None
    record = {key: value for key, value in properties.items() if value is not None}
    record["incident_id"] = incident_id
    name = properties.get("poly_IncidentName")
    record["title"] = name if name not in (None, "") else str(incident_id)
    record["geometry"] = feature.get("geometry")
    return record


class Api:
    """One method per wildfire feed operation."""

    def __init__(self, http: Any, map_key: Callable[[], str] | None = None) -> None:
        self._http = http
        self._map_key = map_key

    def get_hotspots(
        self,
        source: str,
        latitude: float,
        longitude: float,
        span_degrees: float = 2.0,
        days: int = 2,
    ) -> dict[str, Any]:
        """GET /api/area/csv/{MAP_KEY}/{source}/{area}/{days}: FIRMS hotspot detections.

        `source` names a FIRMS source (LANDSAT_NRT, MODIS_NRT, MODIS_SP,
        VIIRS_NOAA20_NRT/SP, VIIRS_NOAA21_NRT/SP, VIIRS_SNPP_NRT/SP,
        GOES_NRT); the coordinates and the span describe the bounding box the
        area-CSV endpoint expects (centre plus span, clamped at the poles);
        `days` is the FIRMS day range (1..5, trailing days). The MAP_KEY rides
        the URL path — resolved per read from the SDK credential store and
        never logged. Anything outside those ranges refuses with a typed
        reason. Detections are satellite estimates: the record carries the
        source's own confidence and brightness values (estimate kind observed).
        """
        if source not in FIRMS_SOURCES:
            raise RefusalError(
                "UNKNOWN_FIRMS_SOURCE", f"{source!r} is not a FIRMS source name"
            )
        if not -90.0 <= latitude <= 90.0:
            raise RefusalError(
                "OUT_OF_RANGE_QUERY", f"latitude {latitude} is outside -90..90"
            )
        if not -180.0 <= longitude <= 180.0:
            raise RefusalError(
                "OUT_OF_RANGE_QUERY", f"longitude {longitude} is outside -180..180"
            )
        if not 0.0 < span_degrees <= 180.0:
            raise RefusalError(
                "OUT_OF_RANGE_QUERY", f"span {span_degrees} is outside (0..180] degrees"
            )
        if not 1 <= days <= 5:
            raise RefusalError(
                "OUT_OF_RANGE_QUERY", f"day range {days} is outside 1..5"
            )
        if self._map_key is None:
            raise ValueError("no FIRMS MAP_KEY resolver is declared; set FIRMS_MAP_KEY")
        west = longitude - span_degrees / 2
        east = longitude + span_degrees / 2
        south = max(-90.0, latitude - span_degrees / 2)
        north = min(90.0, latitude + span_degrees / 2)
        area = f"{_degree(west)},{_degree(south)},{_degree(east)},{_degree(north)}"
        path = FIRMS_CSV_PATH.format(
            map_key=self._map_key(), source=source, area=area, days=days
        )
        try:
            response = self._http.get(path)
        except Exception:  # noqa: BLE001 — the injected client's own exception
            # types are not the connector's to name; every one of them carries
            # the request URL, which embeds the MAP_KEY. Re-raise key-free and
            # unchained (the family's key-free refusal line).
            raise ValueError("the FIRMS endpoint could not be reached") from None
        if response.status_code != 200:
            # Never name the URL: it embeds the MAP_KEY.
            raise ValueError(f"FIRMS returned HTTP {response.status_code}")
        return {"hotspots": _parse_hotspot_csv(response.text)}

    def get_incidents(self) -> dict[str, Any]:
        """GET the NIFC WFIGS current-perimeters feature service: incident records.

        The current interagency wildfire incident perimeters — name, unique
        identifier, size (acres), containment, cause, discovery time and the
        mapped perimeter geometry — as flat records under ``incidents``.
        Keyless: the service is a public document (U.S. public domain). The
        Api normalizes before declaring (the family pattern): each feature's
        fields are lifted onto top-level keys with the deterministic incident
        identity and title, so the declared source reads a usable record
        identity without the SDK parsing ArcGIS GeoJSON. The perimeter is
        coarse mapped geometry, an estimate the engine labels as such; the
        record never names a natural person as its subject.
        """
        document = self._http.get(
            INCIDENT_QUERY_URL,
            params={
                "where": "1=1",
                "outFields": INCIDENT_OUT_FIELDS,
                "maxAllowableOffset": 0.001,
                "outSR": 4326,
                "f": "geojson",
            },
        ).json()
        features = document.get("features") if isinstance(document, dict) else None
        if not isinstance(features, list):
            raise TypeError("NIFC WFIGS returned an unexpected feature document")
        records: list[dict[str, Any]] = []
        for feature in features:
            record = _incident_record(feature)
            if record is not None:
                records.append(record)
        return {"incidents": records}
