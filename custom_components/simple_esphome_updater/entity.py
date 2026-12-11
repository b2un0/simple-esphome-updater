"""Base entity shared by all platforms."""

from __future__ import annotations

from esphome_dashboard_api import ConfiguredDevice
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import UpdaterCoordinator, device_info


class UpdaterEntity(CoordinatorEntity[UpdaterCoordinator]):
    """Entity bound to one dashboard device."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: UpdaterCoordinator, name: str, key: str) -> None:
        """Initialize with the dashboard device name and entity key."""
        super().__init__(coordinator)
        self._name = name
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_{name}_{key}"
        self._attr_device_info = device_info(coordinator, name)

    @property
    def _device(self) -> ConfiguredDevice | None:
        """Current dashboard data of the device, None if gone."""
        return self.coordinator.data.get(self._name)
