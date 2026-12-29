from __future__ import annotations

import json
from unittest.mock import AsyncMock

import pytest
from test_entity_setup import CONFIG_PAYLOAD, DEVICE_PAYLOAD, _client, _setup

from custom_components.zte_kids.const import CONF_DEVICE_POLLING
from custom_components.zte_kids.diagnostics import async_get_config_entry_diagnostics
from custom_components.zte_kids.sdk.models import Device

pytestmark = pytest.mark.usefixtures("enable_custom_integrations")

PERSONAL = {
    "name": "p-name",
    "deviceDefaultName": "p-default-name",
    "device_name": "p-device-name",
    "deviceId": "p-device-id",
    "groupid": "p-group",
    "email": "p-email",
    "birthday": "p-birthday",
    "addr": [{"coordinate": "p-coordinate", "addrDetail": "p-detail"}],
}


@pytest.mark.asyncio
async def test_diagnostics_hold_no_personal_data(hass) -> None:
    client = _client()
    client.devices.list_related_devices = AsyncMock(
        return_value=[Device.from_payload({**DEVICE_PAYLOAD, **PERSONAL})]
    )
    client.configuration.get_system_config = AsyncMock(
        return_value={**CONFIG_PAYLOAD, **PERSONAL}
    )
    entry = await _setup(hass, client)
    hass.config_entries.async_update_entry(
        entry,
        options={
            CONF_DEVICE_POLLING: {
                "imei-gone": {"enabled": False},
                "imei-1": {"enabled": True},
            }
        },
    )

    result = await async_get_config_entry_diagnostics(hass, entry)

    text = json.dumps(result)
    assert "p-" not in text
    assert "imei-" not in text
    # same index as the device it belongs to
    assert result["entry_options"][CONF_DEVICE_POLLING] == {
        "device_0": {"enabled": True},
        "device_1": {"enabled": False},
    }

    await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
