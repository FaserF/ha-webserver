"""Initial setup for the Webserver App integration."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from . import config_flow  # noqa: F401
from .const import DOMAIN
from .coordinator import WebserverAppDataUpdateCoordinator
from .frontend import async_setup_frontend
from .ha_sentinel_discovery import async_register_with_ha_sentinel
from .pii_migration import async_sanitize_entry_and_registry

_LOGGER = logging.getLogger(__name__)

PLATFORMS = ["sensor", "button", Platform.UPDATE]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Webserver App from a config entry."""
    await async_sanitize_entry_and_registry(hass, entry, "Webserver App")
    coordinator = WebserverAppDataUpdateCoordinator(hass, entry)

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    entry.async_create_background_task(
        hass,
        coordinator.async_refresh(),
        f"{DOMAIN}_first_refresh_{entry.entry_id}",
    )

    entry.async_create_background_task(
        hass,
        async_register_with_ha_sentinel(hass, entry),
        f"{entry.domain}_ha_sentinel_discovery",
    )
    show_sidebar = bool(entry.options.get("show_in_sidebar", False))
    entry.async_on_unload(
        await async_setup_frontend(hass, show_in_sidebar=show_sidebar)
    )
    return True


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry when options change."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)

    return unload_ok
