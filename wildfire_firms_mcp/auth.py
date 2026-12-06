"""The one place the wildfire client is declared, from SDK components."""

from scion_sdk.auth.declare import NoAuth, client_factory
from scion_sdk.credentials.resolution import resolve_secret_reference

from .api_client import Api

# The FIRMS MAP_KEY rides the URL path (/api/area/csv/<KEY>/<SOURCE>/<AREA>/
# <DAYS>) — a placement the SDK's header-or-query ApiKey cannot express — so
# it is resolved per read from the SDK credential resolver (environment +
# OpenBao, bounded) and interpolated into the path by the Api; the key is
# never logged: a failed read names the address that failed, never the URL.
# The NIFC WFIGS perimeter service is keyless. Both reads therefore ride one
# SDK-governed client with no outbound auth of its own; the split between the
# keyed FIRMS read and the keyless WFIGS read is the path key above. Auth
# scheme, TLS profile, delegation, retries and credential rotation remain SDK
# components.
_http = client_factory(
    url_env="WILDFIRE_FIRMS_BASE_URL",
    auth=NoAuth(),
    tls="wildfire-firms",
    delegation=False,
)

#: The FIRMS MAP_KEY reference — resolved by the SDK credential resolver.
MAP_KEY_REF = "env:FIRMS_MAP_KEY"


def firms_map_key() -> str:
    """Resolve the FIRMS MAP_KEY from the SDK credential store; never log it."""
    return resolve_secret_reference(MAP_KEY_REF)


def get_client() -> Api:
    """Return the wildfire client over the SDK-governed HTTP client."""
    return Api(_http(), map_key=firms_map_key)
