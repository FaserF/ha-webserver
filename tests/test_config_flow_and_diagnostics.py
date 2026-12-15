"""Unit tests for Webserver App config flow and diagnostics."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.webserver_app.config_flow import (
    WebserverAppConfigFlow,
    WebserverAppOptionsFlowHandler,
)
from custom_components.webserver_app.const import CONF_ADDON_SLUG, CONF_PORT, DOMAIN
from custom_components.webserver_app.diagnostics import (
    async_get_config_entry_diagnostics,
)


async def test_config_flow_user_and_options_forms(hass: HomeAssistant) -> None:
    """Verify user and options flows render forms cleanly without errors."""
    mock_supervisor = MagicMock()
    mock_supervisor.addons.list = AsyncMock(return_value=[])
    mock_supervisor.addons.addon_info = AsyncMock(side_effect=Exception("not found"))

    flow = WebserverAppConfigFlow()
    flow.hass = hass

    with patch(
        "custom_components.webserver_app.config_flow.get_supervisor_client",
        return_value=mock_supervisor,
    ):
        result = await flow.async_step_user()

    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "user"
    assert result["data_schema"] is not None

    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_ADDON_SLUG: "apache2", CONF_PORT: 80},
        options={"update_interval": 15},
    )
    entry.add_to_hass(hass)

    options_flow = WebserverAppOptionsFlowHandler()
    options_flow.hass = hass
    options_flow.handler = entry.entry_id
    opt_result = await options_flow.async_step_init()

    assert opt_result["type"] == FlowResultType.FORM
    assert opt_result["step_id"] == "init"
    assert opt_result["data_schema"] is not None


async def test_diagnostics_uses_device_registry_helper(hass: HomeAssistant) -> None:
    """Verify diagnostics lists devices for the config entry across HA versions."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_ADDON_SLUG: "apache2", CONF_PORT: 80, "token": "secret"},
        options={},
    )
    entry.add_to_hass(hass)

    dev_reg = dr.async_get(hass)
    dev_reg.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, "apache2")},
        name="Apache2",
        manufacturer="FaserF",
        model="Webserver App",
        sw_version="3.4.14",
    )

    diag = await async_get_config_entry_diagnostics(hass, entry)

    assert diag["config_entry"]["data"]["token"] == "**REDACTED**"
    assert len(diag["registry_debug"]["devices"]) == 1
    assert diag["registry_debug"]["devices"][0]["name"] == "Apache2"


async def test_hassio_discovery_migrates_replaced_repo_slug(
    hass: HomeAssistant,
) -> None:
    """Verify hassio discovery migrates an existing entry when repo slug changed."""
    from types import SimpleNamespace

    existing = MockConfigEntry(
        domain=DOMAIN,
        title="Webserver (edfe50eb_nginx)",
        data={CONF_ADDON_SLUG: "edfe50eb_nginx", CONF_PORT: 80},
        unique_id="edfe50eb_nginx_80",
        entry_id="existing_webserver_entry",
    )
    existing.add_to_hass(hass)
    hass.config_entries.async_entries = lambda domain=None, include_ignore=None: [
        existing
    ]

    mock_supervisor = MagicMock()
    mock_supervisor.addons.list = AsyncMock(
        return_value=[SimpleNamespace(slug="605cee21_nginx")]
    )

    flow = WebserverAppConfigFlow()
    flow.hass = hass
    discovery_info = SimpleNamespace(slug="605cee21_nginx", uuid="new-uuid", config={})

    with (
        patch(
            "custom_components.webserver_app.config_flow.get_supervisor_client",
            return_value=mock_supervisor,
        ),
        patch.object(
            hass.config_entries, "async_reload", new=AsyncMock(return_value=True)
        ),
    ):
        result = await flow.async_step_hassio(discovery_info)  # type: ignore[arg-type]

    assert result["type"] == FlowResultType.ABORT
    assert result["reason"] == "already_configured"
    assert existing.data == {CONF_ADDON_SLUG: "605cee21_nginx", CONF_PORT: 80}
    assert existing.unique_id == "605cee21_nginx_80"
    assert existing.title == "Webserver (605cee21_nginx)"
