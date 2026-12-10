---
name: wildfire-firms-operations
skill_type: skill
domain: connector
description: >-
  Read the NASA FIRMS hotspot detections and the NIFC incident perimeters
  through the connector's MCP tools. Use when answering questions about
  active fire detections, hotspot confidence or current wildfire incidents.
---

# Wildfire FIRMS operations

1. Read hotspot detections with `wildfire_firms_get_hotspots`, naming a FIRMS
   source (for example `VIIRS_NOAA21_NRT`), a centre point and a span in
   degrees; the day range is 1..5. The MAP_KEY rides the URL path and is
   never logged.
2. Read current incident perimeters with `wildfire_firms_get_incidents` —
   name, size (acres), containment, cause and the mapped perimeter.
3. Report detections with their ids, acquisition dates, confidence and
   brightness values, and incidents with their names, sizes and containment.
   Hotspot detections are satellite estimates and incident perimeters are
   coarse mapped estimates — say so with every answer.
4. Never invent a detection or an incident the feeds do not report; name the
   feed, its source and its time basis with every answer.
5. Fires are events, never people: closures affect people, but no answer
   names a natural person as a subject of the data.
