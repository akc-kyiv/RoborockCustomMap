"""Roborock Custom Map integration."""

from __future__ import annotations

from datetime import datetime

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.util import dt as dt_util

from .const import CONF_MAP_ROTATION, DOMAIN, MAP_REFRESH_INTERVAL

PLATFORMS = [Platform.IMAGE, Platform.SELECT]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Roborock Custom map from a config entry."""
    roborock_entries = hass.config_entries.async_entries("roborock")
    coordinators = []

    @callback
    def unload_this_entry() -> None:
        hass.async_create_task(hass.config_entries.async_reload(entry.entry_id))

    for r_entry in roborock_entries:
        if r_entry.state == ConfigEntryState.LOADED:
            coordinators.extend(r_entry.runtime_data.v1)
            r_entry.async_on_unload(unload_this_entry)

    if not coordinators:
        raise ConfigEntryNotReady("No Roborock entries loaded. Cannot start.")

    entry.runtime_data = coordinators

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN].setdefault(entry.entry_id, {})
    hass.data[DOMAIN][entry.entry_id].setdefault(CONF_MAP_ROTATION, {})

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    refreshing: set[str] = set()

    async def refresh_maps(_now: datetime) -> None:
        """Refresh the map of every vacuum that is cleaning.

        The core coordinator only asks for a new map when its last attempt is
        older than 30 seconds, so the attempt is aged before the refresh. A full
        refresh keeps the coordinator's own polling schedule in step.
        """
        for coordinator in coordinators:
            duid = coordinator.duid
            if duid in refreshing or not coordinator.properties_api.status.in_cleaning:
                continue
            refreshing.add(duid)
            try:
                coordinator._last_home_update_attempt = dt_util.utc_from_timestamp(0)
                await coordinator.async_refresh()
            finally:
                refreshing.discard(duid)

    entry.async_on_unload(
        async_track_time_interval(
            hass, refresh_maps, MAP_REFRESH_INTERVAL, cancel_on_shutdown=True
        )
    )

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
    return unloaded
