"""MCP connector for the NASA FIRMS wildfire feeds."""

from scion_sdk.connector import Connector

from .api_client import Api
from .auth import get_client

connector = Connector(
    api=Api,
    get_client=get_client,
    instructions=(
        "Operate the NASA FIRMS wildfire feeds. Read the hotspot detections "
        "and the incident perimeters; the feeds are public documents — never "
        "invent a detection or an incident they do not report."
    ),
)
