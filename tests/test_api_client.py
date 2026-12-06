"""Tests of the wildfire client logic and its declarations. SDK behavior is tested by the SDK plugin."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest

from wildfire_firms_mcp.api_client import (
    INCIDENT_OUT_FIELDS,
    INCIDENT_QUERY_URL,
    Api,
)
from wildfire_firms_mcp.connector_contracts import LOCATIONS
from wildfire_firms_mcp.connector_sources import SOURCES

PKG = Path(__file__).resolve().parents[1] / "wildfire_firms_mcp"

#: One FIRMS VIIRS detection row with the sensor's real header.
CSV_TEXT = (
    "latitude,longitude,bright_ti4,scan,track,acq_date,acq_time,satellite,"
    "instrument,confidence,version,bright_ti5,frp,daynight\n"
    "34.5,-118.25,312.15,2210,1105,2026-12-05,1135,VIIRS NOAA-21,AI,h,1.7N,"
    "305.2,12.5,N\n"
)


def _source_entries(sources: tuple[dict[str, Any], ...]) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for declaration in sources:
        for value in declaration.values():
            if isinstance(value, list):
                entries.extend(entry for entry in value if isinstance(entry, dict))
    return entries


def _sources_by_id() -> dict[str, dict[str, Any]]:
    return {entry["source_id"]: entry for entry in _source_entries(SOURCES)}


# spec: CONN-WILDFIRE-FIRMS-MCP-R001
@pytest.mark.spec("CONN-WILDFIRE-FIRMS-MCP-R001")
def test_hotspots_query_the_firms_csv_endpoint() -> None:
    http = MagicMock()
    http.get.return_value.status_code = 200
    http.get.return_value.text = CSV_TEXT
    api = Api(http, map_key=lambda: "test-key")

    api.get_hotspots("VIIRS_NOAA21_NRT", 34.0, -118.0)

    http.get.assert_called_once_with(
        "/api/area/csv/test-key/VIIRS_NOAA21_NRT/-119.0,33.0,-117.0,35.0/2"
    )


# spec: CONN-WILDFIRE-FIRMS-MCP-R001
@pytest.mark.spec("CONN-WILDFIRE-FIRMS-MCP-R001")
def test_hotspots_normalize_their_records() -> None:
    http = MagicMock()
    http.get.return_value.status_code = 200
    http.get.return_value.text = CSV_TEXT
    api = Api(http, map_key=lambda: "test-key")

    result = api.get_hotspots("VIIRS_NOAA21_NRT", 34.5, -118.25, days=1)

    (record,) = result["hotspots"]
    assert record["detection_id"] == "VIIRS NOAA-21:2026-12-05:1135:2210:1105"
    assert record["title"] == "VIIRS NOAA-21 2026-12-05"
    assert record["latitude"] == 34.5
    assert record["longitude"] == -118.25
    assert record["acq_date"] == "2026-12-05"
    assert record["acq_time"] == "1135"
    assert record["satellite"] == "VIIRS NOAA-21"
    assert record["confidence"] == "h"
    assert record["bright_ti4"] == "312.15"
    assert record["frp"] == "12.5"
    assert record["daynight"] == "N"


# spec: CONN-WILDFIRE-FIRMS-MCP-R001
@pytest.mark.spec("CONN-WILDFIRE-FIRMS-MCP-R001")
@pytest.mark.parametrize(
    "source",
    ["MODIS", "viirs_noaa21_nrt", "VIIRS_NOAA21", "", "MODIS_NRT_X", "../etc/passwd"],
)
def test_a_source_name_outside_the_firms_set_refuses(source: str) -> None:
    with pytest.raises(ValueError):
        Api(MagicMock()).get_hotspots(source, 34.0, -118.0)


# spec: CONN-WILDFIRE-FIRMS-MCP-R001
@pytest.mark.spec("CONN-WILDFIRE-FIRMS-MCP-R001")
@pytest.mark.parametrize(
    ("latitude", "longitude", "span_degrees", "days"),
    [
        (91.0, -118.0, 2.0, 2),
        (-91.0, -118.0, 2.0, 2),
        (34.0, 181.0, 2.0, 2),
        (34.0, -181.0, 2.0, 2),
        (34.0, -118.0, 0.0, 2),
        (34.0, -118.0, 181.0, 2),
        (34.0, -118.0, 2.0, 0),
        (34.0, -118.0, 2.0, 6),
    ],
)
def test_coordinates_outside_their_ranges_refuse(
    latitude: float, longitude: float, span_degrees: float, days: int
) -> None:
    with pytest.raises(ValueError):
        Api(MagicMock()).get_hotspots("VIIRS_NOAA21_NRT", latitude, longitude, span_degrees, days)


# spec: CONN-WILDFIRE-FIRMS-MCP-R001
@pytest.mark.spec("CONN-WILDFIRE-FIRMS-MCP-R001")
def test_a_non_csv_response_refuses() -> None:
    http = MagicMock()
    http.get.return_value.status_code = 200
    http.get.return_value.text = "<!DOCTYPE html><html>Invalid MAP_KEY.</html>"
    api = Api(http, map_key=lambda: "test-key")

    with pytest.raises(ValueError, match="non-CSV"):
        api.get_hotspots("VIIRS_NOAA21_NRT", 34.0, -118.0)


# spec: CONN-WILDFIRE-FIRMS-MCP-R001
@pytest.mark.spec("CONN-WILDFIRE-FIRMS-MCP-R001")
def test_an_http_error_response_refuses_without_naming_the_key() -> None:
    http = MagicMock()
    http.get.return_value.status_code = 400
    api = Api(http, map_key=lambda: "test-key")

    with pytest.raises(ValueError) as excinfo:
        api.get_hotspots("VIIRS_NOAA21_NRT", 34.0, -118.0)

    assert "test-key" not in str(excinfo.value)


# spec: CONN-WILDFIRE-FIRMS-MCP-R001
@pytest.mark.spec("CONN-WILDFIRE-FIRMS-MCP-R001")
def test_incidents_query_the_wfigs_service() -> None:
    http = MagicMock()
    api = Api(http)

    api.get_incidents()

    http.get.assert_called_once_with(
        INCIDENT_QUERY_URL,
        params={
            "where": "1=1",
            "outFields": INCIDENT_OUT_FIELDS,
            "maxAllowableOffset": 0.001,
            "outSR": 4326,
            "f": "geojson",
        },
    )


# spec: CONN-WILDFIRE-FIRMS-MCP-R002
@pytest.mark.spec("CONN-WILDFIRE-FIRMS-MCP-R002")
def test_the_declared_sources_map_onto_the_geospatial_class() -> None:
    sources = _sources_by_id()

    hotspots = sources["wildfire_firms_hotspots"]
    assert hotspots["record_type"] == "WildfireEvent"
    assert hotspots["records_path"] == "hotspots"
    assert hotspots["id_field"] == "detection_id"
    assert hotspots["title_field"] == "title"
    assert hotspots["tool"] == "wildfire_firms_get_hotspots"
    assert hotspots["mapping"]["ontology_class"] == "WildfireEvent"
    assert hotspots["mapping"]["fields"] == {
        "geoLatitude": "latitude",
        "geoLongitude": "longitude",
        "observedAt": "acq_date",
    }

    incidents = sources["wildfire_nifc_incidents"]
    assert incidents["record_type"] == "WildfireEvent"
    assert incidents["records_path"] == "features"
    assert incidents["id_field"] == "properties.attr_UniqueFireIdentifier"
    assert incidents["title_field"] == "properties.poly_IncidentName"
    assert incidents["tool"] == "wildfire_firms_get_incidents"
    assert incidents["mapping"]["ontology_class"] == "WildfireEvent"
    assert incidents["mapping"]["fields"] == {"eventMagnitude": "properties.attr_IncidentSize"}

    assert len(sources) == 2


# spec: CONN-WILDFIRE-FIRMS-MCP-R003
@pytest.mark.spec("CONN-WILDFIRE-FIRMS-MCP-R003")
def test_the_ontology_declares_only_sync_bookkeeping() -> None:
    body = (PKG / "ontology" / "wildfire-firms.ttl").read_text(encoding="utf-8")

    assert ":WildfireFirmsSyncRun a owl:Class" in body
    assert "rdfs:subClassOf core:Event" in body
    for domain_class in (
        ":WildfireEvent a",
        ":Fix a",
        ":Track a",
        ":Prediction a",
        ":Person a",
    ):
        assert domain_class not in body, f"the connector re-declares {domain_class}"


# spec: CONN-WILDFIRE-FIRMS-MCP-R004
@pytest.mark.spec("CONN-WILDFIRE-FIRMS-MCP-R004")
def test_the_connector_never_tracks_a_person() -> None:
    for entry in _source_entries(SOURCES):
        assert "person" not in entry["record_type"].lower()
        assert "person" not in entry["mapping"]["ontology_class"].lower()
    for location in LOCATIONS:
        assert all("person" not in held.lower() for held in location.holds)
    body = (PKG / "ontology" / "wildfire-firms.ttl").read_text(encoding="utf-8")
    assert ":Person" not in body
