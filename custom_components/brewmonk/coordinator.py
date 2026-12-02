"""DataUpdateCoordinator for Brew Monk."""

from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import BrewMonkAuthError, BrewMonkClient, BrewMonkData, BrewMonkError
from .const import CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class BrewMonkCoordinator(DataUpdateCoordinator[BrewMonkData]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, client: BrewMonkClient) -> None:
        minutes = entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(minutes=minutes),
        )
        self.client = client

    async def _async_update_data(self) -> BrewMonkData:
        try:
            return await self.client.fetch()
        except BrewMonkAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except BrewMonkError as err:
            raise UpdateFailed(str(err)) from err
