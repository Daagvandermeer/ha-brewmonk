"""Binary sensors for Brew Monk kettles."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import BrewMonkConfigEntry
from .entity import BrewEntity, KettleEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BrewMonkConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    runtime = entry.runtime_data
    kettles = runtime.data.data.kettles
    entities: list[BinarySensorEntity] = [
        KettleOnline(runtime.data, kettle, "online") for kettle in kettles
    ]
    if kettles:
        entities += [
            BrewActive(runtime.brew, kettles[0], "active"),
            BrewHeating(runtime.brew, kettles[0], "heating"),
        ]
    async_add_entities(entities)


class KettleOnline(KettleEntity, BinarySensorEntity):
    """Whether the kettle is connected to the platform (ONLINE/OFFLINE on Equipment)."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    @property
    def is_on(self) -> bool | None:
        return self.kettle.online if self.kettle else None

    @property
    def extra_state_attributes(self) -> dict[str, str | None] | None:
        return {"network": self.kettle.network} if self.kettle else None


class BrewActive(BrewEntity, BinarySensorEntity):
    """On while a brew session is running on the platform."""

    _attr_device_class = BinarySensorDeviceClass.RUNNING
    _attr_translation_key = "brewing"

    @property
    def is_on(self) -> bool:
        return self.brew is not None

    @property
    def extra_state_attributes(self) -> dict[str, object] | None:
        if not self.brew:
            return None
        return {
            "brew_id": self.brew.id,
            "recipe": self.brew.name,
            "paused": self.brew.paused,
        }


class BrewHeating(BrewEntity, BinarySensorEntity):
    """Whether the heating element is on right now."""

    _attr_device_class = BinarySensorDeviceClass.HEAT
    _attr_translation_key = "heating"

    @property
    def is_on(self) -> bool | None:
        return self.brew.heating if self.brew else False
