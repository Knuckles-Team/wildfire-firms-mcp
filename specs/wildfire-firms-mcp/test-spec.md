# CONN-WILDFIRE-FIRMS-MCP — Test specification

| Test ID | Requirement | Proving test |
|---|---|---|
| T-001 | `CONN-WILDFIRE-FIRMS-MCP-R001` | `tests/test_api_client.py::test_hotspots_query_the_firms_csv_endpoint` |
| T-002 | `CONN-WILDFIRE-FIRMS-MCP-R001` | `tests/test_api_client.py::test_hotspots_normalize_their_records` |
| T-003 | `CONN-WILDFIRE-FIRMS-MCP-R001` | `tests/test_api_client.py::test_a_source_name_outside_the_firms_set_refuses` |
| T-004 | `CONN-WILDFIRE-FIRMS-MCP-R001` | `tests/test_api_client.py::test_coordinates_outside_their_ranges_refuse` |
| T-005 | `CONN-WILDFIRE-FIRMS-MCP-R001` | `tests/test_api_client.py::test_a_non_csv_response_refuses` |
| T-006 | `CONN-WILDFIRE-FIRMS-MCP-R001` | `tests/test_api_client.py::test_an_http_error_response_refuses_without_naming_the_key` |
| T-007 | `CONN-WILDFIRE-FIRMS-MCP-R001` | `tests/test_api_client.py::test_incidents_query_the_wfigs_service` |
| T-008 | `CONN-WILDFIRE-FIRMS-MCP-R002` | `tests/test_api_client.py::test_the_declared_sources_map_onto_the_geospatial_class` |
| T-009 | `CONN-WILDFIRE-FIRMS-MCP-R003` | `tests/test_api_client.py::test_the_ontology_declares_only_sync_bookkeeping` |
| T-010 | `CONN-WILDFIRE-FIRMS-MCP-R004` | `tests/test_api_client.py::test_the_connector_never_tracks_a_person` |
| T-011 | `CONN-WILDFIRE-FIRMS-MCP-R001` | `tests/test_api_client.py::test_a_transport_failure_refuses_without_naming_the_key` |
| T-012 | `CONN-WILDFIRE-FIRMS-MCP-R001` | `tests/test_api_client.py::test_incidents_normalize_their_records` |

SDK-generated behavior tests (fleet name, content, ontology, source, startup,
version) run from the SDK pytest plugin in any environment that installs it;
this repository copies none of them.
