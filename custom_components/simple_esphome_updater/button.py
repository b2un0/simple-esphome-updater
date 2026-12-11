"""Buttons: flash, compile."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from esphome_dashboard_api import ConfiguredDevice
from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import UpdaterConfigEntry
from .coordinator import UpdaterCoordinator, is_reachable
from .entity import UpdaterEntity

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class UpdaterButtonDescription(ButtonEntityDescription):
    """Button description."""

    upload: bool
    # Extra availability rule on top of "device known and not busy".
    needs: Callable[[ConfiguredDevice], bool] = lambda _dev: True


BUTTONS = (
    UpdaterButtonDescription(
        key="flash",
        translation_key="flash",
        upload=True,
        needs=lambda dev: bool(dev.get("address")) and is_reachable(dev),
    ),
    UpdaterButtonDescription(key="compile", translation_key="compile", upload=False),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: UpdaterConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Create buttons for every device, including ones that show up later."""
    coordinator = entry.runtime_data
    known: set[str] = set()

    @callback
    def _add_new() -> None:
        new = set(coordinator.data) - known
        known.update(new)
        async_add_entities(
            UpdaterButton(coordinator, name, desc)
            for name in sorted(new)
            for desc in BUTTONS
        )

    _add_new()
    entry.async_on_unload(coordinator.async_add_listener(_add_new))


class UpdaterButton(UpdaterEntity, ButtonEntity):
    """One action for one dashboard device."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    entity_description: UpdaterButtonDescription

    def __init__(
        self,
        coordinator: UpdaterCoordinator,
        name: str,
        description: UpdaterButtonDescription,
    ) -> None:
        """Initialize."""
        super().__init__(coordinator, name, description.key)
        self.entity_description = description

    @property
    def available(self) -> bool:
        """Unavailable while busy, gone from the dashboard, or not applicable."""
        dev = self._device
        return (
            super().available
            and dev is not None
            and self._name not in self.coordinator.active
            and self.entity_description.needs(dev)
        )

    @property
    def extra_state_attributes(self) -> dict[str, str | None]:
        """Show versions for context."""
        dev = self._device or {}
        return {
            "deployed_version": dev.get("deployed_version"),
            "available_version": dev.get("current_version"),
        }

    async def async_press(self) -> None:
        """Start the job in the background; progress/failure via notification."""
        self.coordinator.start_job(self._name, upload=self.entity_description.upload)
