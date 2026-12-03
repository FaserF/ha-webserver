"""Config flow for the Webserver App integration."""

from __future__ import annotations

import asyncio
import logging
from typing import Any, cast

import voluptuous as vol
from aiohasupervisor import SupervisorError
from homeassistant.components.hassio import get_supervisor_client
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.service_info.hassio import HassioServiceInfo

from .const import (
    CONF_ADDON_SLUG,
    CONF_PORT,
    DEFAULT_PORT,
    DOMAIN,
    SUPPORTED_ADDON_SLUGS,
)

_LOGGER = logging.getLogger(__name__)


class WebserverAppConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Webserver App."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the flow."""
        self._addon_slug: str | None = None
        self._port: int = DEFAULT_PORT

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        _LOGGER.debug("ConfigFlow: async_step_user called")
        errors: dict[str, str] = {}

        if user_input is not None:
            self._addon_slug = user_input[CONF_ADDON_SLUG]
            self._port = user_input[CONF_PORT]

            supervisor = get_supervisor_client(self.hass)
            target_slug = self._addon_slug

            try:
                async with asyncio.timeout(10):
                    try:
                        info = await supervisor.addons.addon_info(target_slug)
                    except SupervisorError:
                        base_slug = target_slug.split("_", 1)[-1]
                        addons = await supervisor.addons.list()
                        matched = next(
                            (
                                a.slug
                                for a in addons
                                if a.slug == target_slug
                                or a.slug.endswith(f"_{target_slug}")
                                or a.slug.endswith(f"_{base_slug}")
                                or a.slug == base_slug
                            ),
                            None,
                        )
                        if not matched:
                            raise
                        target_slug = matched
                        info = await supervisor.addons.addon_info(target_slug)

                    state = (
                        info.state.value
                        if hasattr(info.state, "value")
                        else str(info.state)
                    )
                    if state != "started":
                        errors["base"] = "cannot_connect"
                    else:
                        user_input[CONF_ADDON_SLUG] = target_slug
                        self._addon_slug = target_slug
            except Exception as err:
                _LOGGER.debug("Error validating addon reachability: %s", err)
                errors["base"] = "cannot_connect"

            if not errors:
                await self.async_set_unique_id(f"{self._addon_slug}_{self._port}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"Webserver ({self._addon_slug})", data=user_input
                )

        # Try to detect installed addons via Supervisor API
        detected_addons = []
        _LOGGER.debug("ConfigFlow: Starting detection")

        try:
            supervisor = get_supervisor_client(self.hass)
            async with asyncio.timeout(10):
                addons = await supervisor.addons.list()
                _LOGGER.debug(
                    "ConfigFlow: Supervisor API returned %s addons", len(addons)
                )

                for addon in addons:
                    slug = addon.slug
                    for supported in SUPPORTED_ADDON_SLUGS:
                        if slug == supported or slug.endswith(f"_{supported}"):
                            _LOGGER.debug(
                                "ConfigFlow: Detected installed supported addon: %s",
                                slug,
                            )
                            detected_addons.append(slug)
                            break
        except Exception as err:
            _LOGGER.debug("ConfigFlow: Exception in detection: %s", err)

        # If we detected something, prioritize it. Otherwise use the full list.
        display_addons = detected_addons if detected_addons else SUPPORTED_ADDON_SLUGS
        _LOGGER.debug("ConfigFlow: Displaying addons: %s", display_addons)

        data_schema = vol.Schema(
            {
                vol.Required(
                    CONF_ADDON_SLUG, default=display_addons[0] if display_addons else ""
                ): vol.In(display_addons),
                vol.Required(CONF_PORT, default=DEFAULT_PORT): cv.port,
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=cast(Any, data_schema),
            errors=errors,
            description_placeholders={"detected": ", ".join(display_addons)},
        )

    async def async_step_hassio(
        self, discovery_info: HassioServiceInfo
    ) -> ConfigFlowResult:
        """Handle supervisor discovery."""
        slug = getattr(discovery_info, "slug", None)
        if not slug:
            return self.async_abort(reason="not_supported")

        matched_slug = None
        for supported in SUPPORTED_ADDON_SLUGS:
            if slug == supported or slug.endswith(f"_{supported}"):
                matched_slug = slug
                break

        if not matched_slug:
            return self.async_abort(reason="not_supported")

        self._addon_slug = matched_slug
        await self.async_set_unique_id(f"{matched_slug}_{DEFAULT_PORT}")
        self._abort_if_unique_id_configured()

        return await self.async_step_hassio_confirm()

    async def async_step_hassio_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm hassio discovery."""
        if user_input is not None:
            return self.async_create_entry(
                title=f"Webserver ({self._addon_slug})",
                data={
                    CONF_ADDON_SLUG: self._addon_slug,
                    CONF_PORT: DEFAULT_PORT,
                },
            )

        return self.async_show_form(
            step_id="hassio_confirm",
            description_placeholders={"addon": self._addon_slug or ""},
        )

    @staticmethod
    def async_get_options_flow(
        config_entry: ConfigEntry,
    ) -> WebserverAppOptionsFlowHandler:
        """Get the options flow for this handler."""
        return WebserverAppOptionsFlowHandler()


class WebserverAppOptionsFlowHandler(OptionsFlow):
    """Handle options flow for Webserver App integration."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        options_schema = vol.Schema(
            {
                vol.Required(
                    "update_interval",
                    default=self.config_entry.options.get("update_interval", 10),
                ): vol.All(vol.Coerce(int), vol.Range(min=1, max=1440)),
            }
        )

        return self.async_show_form(
            step_id="init", data_schema=cast(Any, options_schema)
        )
