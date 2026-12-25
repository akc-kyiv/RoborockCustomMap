"""Constants for Roborock Custom Map integration."""

from datetime import timedelta

DOMAIN = "roborock_custom_map"

CONF_MAP_ROTATION = "map_rotation"
DEFAULT_MAP_ROTATION = 0
MAP_ROTATION_OPTIONS = (0, 90, 180, 270)

SIGNAL_ROTATION_CHANGED = "roborock_custom_map_rotation_changed"

# The core integration refreshes the map every 30 seconds while cleaning.
MAP_REFRESH_INTERVAL = timedelta(seconds=10)
