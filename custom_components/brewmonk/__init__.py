"""The Brew Monk integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_create_clientsession

from .api import BrewMonkClient
from .coordinator import BrewMonkCoordinator

PLATFORMS = [Platform.BINARY_SENSOR, Platform.SENSOR]

type BrewMonkConfigEntry = ConfigEntry[BrewMonkCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: BrewMonkConfigEntry) -> bool:
    # Own session = own cookie jar, so the Django login cookie is kept per entry
    session = async_create_clientsession(hass)
    client = BrewMonkClient(session, entry.data[CONF_USERNAME], entry.data[CONF_PASSWORD])
    coordinator = BrewMonkCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: BrewMonkConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: BrewMonkConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
