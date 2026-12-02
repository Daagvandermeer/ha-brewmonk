"""Sensors for the Brew Monk hydrometer and kettles."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfElectricPotential,
    UnitOfPower,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import BrewMonkConfigEntry
from .api import BrewMonkData
from .const import BASE_URL
from .coordinator import BrewMonkCoordinator
from .entity import KettleEntity, device_info
from .parser import Equipment, battery_percent, sg_to_plato


def _latest(key: str) -> Callable[[BrewMonkData], Any]:
    def fn(d: BrewMonkData) -> Any:
        return d.latest.values.get(key) if d.latest else None
    return fn


def _hyd(attr: str) -> Callable[[BrewMonkData], Any]:
    def fn(d: BrewMonkData) -> Any:
        return getattr(d.hydrometers[0], attr) if d.hydrometers else None
    return fn


@dataclass(frozen=True, kw_only=True)
class BrewMonkSensorDescription(SensorEntityDescription):
    value_fn: Callable[[BrewMonkData], Any]


SENSORS: tuple[BrewMonkSensorDescription, ...] = (
    BrewMonkSensorDescription(
        key="gravity",
        translation_key="gravity",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=3,
        value_fn=_latest("gravity"),
    ),
    BrewMonkSensorDescription(
        key="plato",
        translation_key="plato",
        native_unit_of_measurement="°P",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: round(sg_to_plato(g), 2)
        if (g := _latest("gravity")(d)) is not None
        else None,
    ),
    BrewMonkSensorDescription(
        key="temperature",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=_latest("temperature"),
    ),
    BrewMonkSensorDescription(
        key="battery_voltage",
        translation_key="battery_voltage",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_latest("battery_voltage"),
    ),
    BrewMonkSensorDescription(
        key="battery",
        device_class=SensorDeviceClass.BATTERY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: battery_percent(v)
        if (v := _latest("battery_voltage")(d)) is not None
        else None,
    ),
    BrewMonkSensorDescription(
        key="last_measurement",
        translation_key="last_measurement",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda d: d.latest.time if d.latest else None,
    ),
    BrewMonkSensorDescription(
        key="fermentation",
        translation_key="fermentation",
        value_fn=lambda d: d.fermentation.name if d.fermentation else None,
    ),
    BrewMonkSensorDescription(
        key="wifi_quality",
        translation_key="wifi_quality",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_hyd("wifi_quality"),
    ),
    BrewMonkSensorDescription(
        key="firmware",
        translation_key="firmware",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_hyd("firmware"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: BrewMonkConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    entities: list[SensorEntity] = []
    if coordinator.data.hydrometers:
        entities.extend(BrewMonkSensor(coordinator, entry, desc) for desc in SENSORS)
    for kettle in coordinator.data.kettles:
        entities.extend(KettleSensor(coordinator, kettle, desc) for desc in KETTLE_SENSORS)
    async_add_entities(entities)


@dataclass(frozen=True, kw_only=True)
class KettleSensorDescription(SensorEntityDescription):
    value_fn: Callable[[Equipment], Any]


KETTLE_SENSORS: tuple[KettleSensorDescription, ...] = (
    KettleSensorDescription(
        key="wifi_quality",
        translation_key="wifi_quality",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda k: k.wifi_quality,
    ),
    KettleSensorDescription(
        key="firmware",
        translation_key="firmware",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda k: k.firmware,
    ),
    KettleSensorDescription(
        key="rated_power",
        translation_key="rated_power",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda k: k.power,
    ),
    KettleSensorDescription(
        key="network",
        translation_key="network",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda k: k.network,
    ),
)


class KettleSensor(KettleEntity, SensorEntity):
    entity_description: KettleSensorDescription

    def __init__(
        self,
        coordinator: BrewMonkCoordinator,
        kettle: Equipment,
        description: KettleSensorDescription,
    ) -> None:
        super().__init__(coordinator, kettle, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        return self.entity_description.value_fn(self.kettle) if self.kettle else None


class BrewMonkSensor(CoordinatorEntity[BrewMonkCoordinator], SensorEntity):
    _attr_has_entity_name = True
    entity_description: BrewMonkSensorDescription

    def __init__(
        self,
        coordinator: BrewMonkCoordinator,
        entry: BrewMonkConfigEntry,
        description: BrewMonkSensorDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        hyd = coordinator.data.hydrometers[0] if coordinator.data.hydrometers else None
        serial = (hyd.serial if hyd and hyd.serial else entry.entry_id).lower()
        self._attr_unique_id = f"{serial}_{description.key}"

        if hyd:
            self._attr_device_info = device_info(hyd, "Brew Monk Hydrometer")

    @property
    def native_value(self) -> Any:
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self.entity_description.key != "fermentation":
            return None
        d = self.coordinator.data
        if not d.fermentation:
            return None
        return {
            "fermentation_id": d.fermentation.id,
            "url": f"{BASE_URL}/fermentation/{d.fermentation.id}",
            "started": d.first.time.isoformat() if d.first else None,
            "measurements": d.count,
        }
