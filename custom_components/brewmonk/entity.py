"""Shared entity helpers for Brew Monk."""

from __future__ import annotations

from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import BASE_URL, DOMAIN, MANUFACTURER
from .coordinator import BrewCoordinator, BrewMonkCoordinator
from .parser import Brew, Equipment


def device_info(eq: Equipment, default_model: str) -> DeviceInfo:
    serial = (eq.serial or eq.title).lower()
    connections = set()
    if eq.serial and len(eq.serial) == 12:
        mac = ":".join(eq.serial[i : i + 2] for i in range(0, 12, 2))
        connections.add((CONNECTION_NETWORK_MAC, mac))
    return DeviceInfo(
        identifiers={(DOMAIN, serial)},
        connections=connections,
        manufacturer=MANUFACTURER,
        model=eq.type or default_model,
        name=eq.name or eq.title,
        serial_number=eq.serial,
        sw_version=eq.firmware,
        configuration_url=f"{BASE_URL}/equipment",
    )


class KettleEntity(CoordinatorEntity[BrewMonkCoordinator]):
    """Base for entities of one kettle, looked up by serial on every update."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: BrewMonkCoordinator, kettle: Equipment, key: str) -> None:
        super().__init__(coordinator)
        self._serial = kettle.serial or kettle.title
        self._attr_unique_id = f"kettle_{self._serial.lower()}_{key}"
        self._attr_device_info = device_info(kettle, "Brew Monk kettle")

    @property
    def kettle(self) -> Equipment | None:
        for k in self.coordinator.data.kettles:
            if (k.serial or k.title) == self._serial:
                return k
        return None

    @property
    def available(self) -> bool:
        return super().available and self.kettle is not None


class BrewEntity(CoordinatorEntity[BrewCoordinator]):
    """Live brew value, shown on the kettle's device.

    The /brew page doesn't say which kettle is brewing, so these entities are
    attached to the first kettle on the account.
    """

    _attr_has_entity_name = True

    def __init__(self, coordinator: BrewCoordinator, kettle: Equipment, key: str) -> None:
        super().__init__(coordinator)
        serial = (kettle.serial or kettle.title).lower()
        self._attr_unique_id = f"kettle_{serial}_brew_{key}"
        self._attr_device_info = device_info(kettle, "Brew Monk kettle")

    @property
    def brew(self) -> Brew | None:
        return self.coordinator.data
