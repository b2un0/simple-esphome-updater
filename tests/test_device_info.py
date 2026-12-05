"""Device link target."""

from types import SimpleNamespace

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.simple_esphome_updater.const import DOMAIN
from custom_components.simple_esphome_updater.coordinator import device_info


def _coordinator(options):
    entry = MockConfigEntry(domain=DOMAIN, options=options)
    return SimpleNamespace(
        config_entry=entry,
        api=SimpleNamespace(url="http://internal:6052"),
        data={"my-device": {"configuration": "my-device.yaml"}},
    )


def test_configuration_url_defaults_to_dashboard_url():
    assert (
        device_info(_coordinator({}), "my-device")["configuration_url"]
        == "http://internal:6052/device/my-device.yaml"
    )


def test_configuration_url_uses_public_url():
    info = device_info(
        _coordinator({"public_url": "https://esphome.example.org"}), "my-device"
    )
    assert (
        info["configuration_url"] == "https://esphome.example.org/device/my-device.yaml"
    )
