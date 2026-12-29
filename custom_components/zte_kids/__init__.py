from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.httpx_client import get_async_client

from .const import DOMAIN
from .coordinator import ZTEKidsDataUpdateCoordinator
from .sdk import ZTEKidsClient

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.typing import ConfigType

    from .coordinator import ZTEKidsDataUpdateCoordinator
    from .sdk import ZTEKidsClient


@dataclass(slots=True)
class RuntimeData:
    client: ZTEKidsClient
    coordinator: ZTEKidsDataUpdateCoordinator


if TYPE_CHECKING:
    ZTEKidsConfigEntry = ConfigEntry[RuntimeData]
else:
    ZTEKidsConfigEntry = Any


CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    from .services import async_register_services

    async_register_services(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ZTEKidsConfigEntry) -> bool:
    from homeassistant.const import CONF_PASSWORD, CONF_SCAN_INTERVAL, CONF_USERNAME

    from .const import PLATFORMS
    from .sdk import Environment
    from .sdk.models import Credentials

    entry_data = dict(entry.data)
    if CONF_SCAN_INTERVAL in entry_data:
        entry_data.pop(CONF_SCAN_INTERVAL)
        hass.config_entries.async_update_entry(entry, data=entry_data)
    if "enable_push" in entry.options:
        # left over from the event stream, which was removed in 0.6.0
        options = {key: value for key, value in entry.options.items() if key != "enable_push"}
        hass.config_entries.async_update_entry(entry, options=options)

    client = ZTEKidsClient(
        environment=Environment.PRODUCTION,
        http_client=get_async_client(hass),
        close_http_client=False,
    )
    coordinator = ZTEKidsDataUpdateCoordinator(
        hass,
        client=client,
        credentials=Credentials(
            username=entry_data[CONF_USERNAME],
            password=entry_data[CONF_PASSWORD],
        ),
        config_entry=entry,
    )
    await coordinator.async_config_entry_first_refresh()

    from .services import async_register_services

    async_register_services(hass)

    entry.runtime_data = RuntimeData(client=client, coordinator=coordinator)
    try:
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    except Exception:
        await coordinator.async_shutdown()
        await client.aclose()
        raise

    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    return True


async def _async_options_updated(hass: HomeAssistant, entry: ZTEKidsConfigEntry) -> None:
    """Apply changed options in place instead of rebuilding the entry.

    The polling number and switch write their setting straight into the entry
    options, so reloading here would take every entity unavailable for the
    length of a full setup - a fresh login included - to land a change the
    coordinator can apply live.
    """
    entry.runtime_data.coordinator.async_options_updated()


async def async_unload_entry(hass: HomeAssistant, entry: ZTEKidsConfigEntry) -> bool:
    from .const import PLATFORMS

    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if not unloaded:
        return False

    runtime_data = entry.runtime_data
    await runtime_data.coordinator.async_shutdown()
    await runtime_data.client.aclose()
    return True
