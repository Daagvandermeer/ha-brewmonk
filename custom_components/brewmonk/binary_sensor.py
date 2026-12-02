"""Binary sensors for Brew Monk kettles."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import BrewMonkConfigEntry
from .entity import KettleEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BrewMonkConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        KettleOnline(coordinator, kettle, "online") for kettle in coordinator.data.kettles
    )


class KettleOnline(KettleEntity, BinarySensorEntity):
    """Whether the kettle is connected to the platform (ONLINE/OFFLINE on Equipment)."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    @property
    def is_on(self) -> bool | None:
        return self.kettle.online if self.kettle else None

    @property
    def extra_state_attributes(self) -> dict[str, str | None] | None:
        return {"network": self.kettle.network} if self.kettle else None
