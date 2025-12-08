"""Sensor platform for Overseerr Requests."""
from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import OverseerrDataUpdateCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Overseerr sensor platform."""
    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]

    sensors = [
        OverseerrStatusSensor(coordinator, entry),
        OverseerrPendingRequestsSensor(coordinator, entry),
        OverseerrTotalRequestsSensor(coordinator, entry),
        OverseerrApprovedRequestsSensor(coordinator, entry),
        OverseerrAvailableRequestsSensor(coordinator, entry),
    ]

    async_add_entities(sensors)


class OverseerrSensorBase(CoordinatorEntity, SensorEntity):
    """Base class for Overseerr sensors."""

    def __init__(
        self,
        coordinator: OverseerrDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_has_entity_name = True
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Overseerr",
            "manufacturer": "Overseerr",
            "model": "Media Request Manager",
            "sw_version": coordinator.data.get("version", "Unknown"),
        }


class OverseerrStatusSensor(OverseerrSensorBase):
    """Sensor for Overseerr connection status."""

    _attr_name = "Status"
    _attr_icon = "mdi:server-network"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(
        self,
        coordinator: OverseerrDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_status"

    @property
    def native_value(self) -> str:
        """Return the state of the sensor."""
        return self.coordinator.data.get("status", "unknown")

    @property
    def extra_state_attributes(self) -> dict[str, str]:
        """Return extra attributes."""
        return {
            "version": self.coordinator.data.get("version", "Unknown"),
        }


class OverseerrPendingRequestsSensor(OverseerrSensorBase):
    """Sensor for pending requests count."""

    _attr_name = "Pending Requests"
    _attr_icon = "mdi:clock-outline"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "requests"

    def __init__(
        self,
        coordinator: OverseerrDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_pending_requests"

    @property
    def native_value(self) -> int:
        """Return the state of the sensor."""
        return self.coordinator.data.get("pending_requests", 0)


class OverseerrTotalRequestsSensor(OverseerrSensorBase):
    """Sensor for total requests count."""

    _attr_name = "Total Requests"
    _attr_icon = "mdi:sigma"
    _attr_state_class = SensorStateClass.TOTAL
    _attr_native_unit_of_measurement = "requests"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(
        self,
        coordinator: OverseerrDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_total_requests"

    @property
    def native_value(self) -> int:
        """Return the state of the sensor."""
        return self.coordinator.data.get("total_requests", 0)


class OverseerrApprovedRequestsSensor(OverseerrSensorBase):
    """Sensor for approved requests count."""

    _attr_name = "Approved Requests"
    _attr_icon = "mdi:check-circle-outline"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "requests"

    def __init__(
        self,
        coordinator: OverseerrDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_approved_requests"

    @property
    def native_value(self) -> int:
        """Return the state of the sensor."""
        return self.coordinator.data.get("approved_requests", 0)


class OverseerrAvailableRequestsSensor(OverseerrSensorBase):
    """Sensor for available requests count."""

    _attr_name = "Available Requests"
    _attr_icon = "mdi:check-all"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "requests"

    def __init__(
        self,
        coordinator: OverseerrDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_available_requests"

    @property
    def native_value(self) -> int:
        """Return the state of the sensor."""
        return self.coordinator.data.get("available_requests", 0)

