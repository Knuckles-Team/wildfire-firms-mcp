# Seam: source ingest lifecycle

Bilateral seam with scion-sdk. Rows: `SCION-SOURCE-INGEST-R001` (source lifecycle), `SCION-SOURCE-INGEST-R018` (live-feed convention).

Provider: scion-sdk SCION-SOURCE-INGEST-R001
Consumer: wildfire-firms-mcp CONN-WILDFIRE-FIRMS-MCP-R002

## Wire shape

- The SDK loads `SOURCES` with `load_declaration` and owns bounded sweeps, durable receipts and checkpoint advance.
- Each source names its tool, `records_path`, `id_field`, `title_field` and field map.
- The connector holds no retention code.

## Refusal codes

- The connector raises no refusal at this seam. The SDK refuses a malformed declaration at load time.
