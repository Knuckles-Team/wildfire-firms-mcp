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

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-WILDFIRE-FIRMS-MCP-R001` | `CONN-WILDFIRE-FIRMS-MCP-R001` (source, range and non-CSV refusals) | n/a: the missing-resolver refusal has no bound test; an unset key fails as an internal error | n/a: each read is stateless and shares no mutable state | `CONN-WILDFIRE-FIRMS-MCP-R001` (rows without identity are skipped) | n/a: reads are idempotent and the connector holds no retry logic | `CONN-WILDFIRE-FIRMS-MCP-R001` (day range 1 to 5 and span bounds) | `CONN-WILDFIRE-FIRMS-MCP-R001` (refusals never name the MAP_KEY) | n/a: the feed paths are constants with no stored state |
| `CONN-WILDFIRE-FIRMS-MCP-R002` | `CONN-WILDFIRE-FIRMS-MCP-R001` (normalized records feed the declared keys) | n/a: the SDK `source_meta` helper builds the declarations | n/a: the declarations are immutable data | n/a: the SDK source lifecycle owns receipts and checkpoints | n/a: the SDK source lifecycle owns replay | n/a: the SDK source lifecycle owns bounded sweeps | n/a: the declarations hold no credential | n/a: the mapping holds no stored state |
| `CONN-WILDFIRE-FIRMS-MCP-R003` | n/a: the ontology takes no input | n/a: the file is packaged with the connector | n/a: the ontology is static | n/a: the ontology is one file | n/a: the ontology is static | n/a: no I/O at runtime | n/a: the ontology holds no credential | n/a: the ontology declares no domain class, so a medulla change needs no connector change |
| `CONN-WILDFIRE-FIRMS-MCP-R004` | `CONN-WILDFIRE-FIRMS-MCP-R002` (record types are fixed by the declaration) | n/a: the check reads packaged files only | n/a: the check is static | n/a: the check is all or nothing | n/a: the check is static | n/a: no I/O at runtime | n/a: the boundary holds no credential | n/a: the boundary holds no stored state |
| `CONN-WILDFIRE-FIRMS-MCP-R005` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-WILDFIRE-FIRMS-MCP-R005` (the bound test fails when a pin leaves the 0.16 line or the lock resolves another line) |
| `CONN-WILDFIRE-FIRMS-MCP-R006` | n/a: the merge change validates the fire-and-air build before any surface moves | n/a: the merge input is the consolidation decision and both connectors' committed surfaces; a missing source refuses the merge before any surface changes | n/a: the merge is a single build-time cutover; no runtime state | `CONN-WILDFIRE-FIRMS-MCP-R006` (a partially moved surface is never served; the cutover is all-or-nothing and the suite must stay green) | `CONN-WILDFIRE-FIRMS-MCP-R006` (the cutover is deterministic: same inputs, same moved surface) | n/a: no runtime limit; the merge budget is set by the builder, not the served surface | n/a: the tool surface is the boundary; upstream auth moves with the tools | `CONN-WILDFIRE-FIRMS-MCP-R006` (a superseding consolidation decision re-points the merge and re-proves the row) |

## Row test entries

- `CONN-WILDFIRE-FIRMS-MCP-R005`: `tests/test_scion_0_16.py::test_the_scion_sdk_0_16_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.16.0,<0.17, reads uv.lock for a resolved 0.16.x scion-sdk, and imports the SDK RefusalError the served refusals ride on.
- `CONN-WILDFIRE-FIRMS-MCP-R006`: `tests/test_merge_retirement.py::test_connector_is_retired_with_pointers` (planned; the merge change adds the test): after the merge change, every row of this connector is RETIRED with a pointer to a fire-and-air row, and no consumer references the retired surface.
