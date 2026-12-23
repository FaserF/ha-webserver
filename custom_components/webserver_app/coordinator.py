"""Data update coordinator for the Webserver App integration."""

from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime, timedelta
from typing import Any

import aiohttp
from aiohasupervisor import SupervisorError
from homeassistant.components.hassio import get_supervisor_client
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

try:
    from homeassistant.helpers.update_coordinator import UpdateFailedUnreachable  # type: ignore[attr-defined]
except ImportError:
    UpdateFailedUnreachable = UpdateFailed  # type: ignore[misc,assignment]

from .const import CONF_ADDON_SLUG, CONF_PORT, DEFAULT_PORT, DOMAIN

_LOGGER = logging.getLogger(__name__)


def get_cert_expiry(cert_path: str) -> datetime | None:
    """Get the expiry date of a certificate file."""
    try:
        from cryptography import x509
        from cryptography.hazmat.backends import default_backend

        with open(cert_path, "rb") as f:
            cert_data = f.read()
            cert = x509.load_pem_x509_certificate(cert_data, default_backend())
            if hasattr(cert, "not_valid_after_utc"):
                return cert.not_valid_after_utc
            return cert.not_valid_after
    except Exception as err:
        _LOGGER.debug("Error reading certificate %s: %s", cert_path, err)
        return None


class WebserverAppDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Class to manage fetching data from Webserver addons."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize."""
        interval = entry.options.get("update_interval", 10)
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(minutes=interval),
        )
        self.entry = entry
        self.addon_slug = entry.data[CONF_ADDON_SLUG]
        self._dismissed_logs: set[str] = set()

    def reset_logs(self) -> None:
        """Dismiss all current log errors and warnings."""
        self._dismissed_logs.update(self.data.get("log_errors_list", []))
        self._dismissed_logs.update(self.data.get("log_warnings_list", []))
        if "log_errors" in self.data:
            self.data["log_errors"] = 0
            self.data["log_errors_list"] = []
        if "log_warnings" in self.data:
            self.data["log_warnings"] = 0
            self.data["log_warnings_list"] = []
        self.async_update_listeners()

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch data from the addon and webserver."""
        supervisor = get_supervisor_client(self.hass)
        data: dict[str, Any] = {}
        try:
            # 1. Fetch Addon Info via Supervisor UNIX socket client
            async with asyncio.timeout(10):
                try:
                    addon_info = await supervisor.addons.addon_info(self.addon_slug)
                except SupervisorError:
                    base_slug = self.addon_slug.split("_", 1)[-1]
                    addons = await supervisor.addons.list()
                    matched_slug = next(
                        (
                            addon.slug
                            for addon in addons
                            if addon.slug == self.addon_slug
                            or addon.slug.endswith(f"_{self.addon_slug}")
                            or addon.slug.endswith(f"_{base_slug}")
                            or addon.slug == base_slug
                        ),
                        None,
                    )
                    if not matched_slug:
                        raise
                    _LOGGER.info(
                        "Auto-discovered installed slug '%s' matching target '%s'",
                        matched_slug,
                        self.addon_slug,
                    )
                    old_slug = self.addon_slug
                    self.addon_slug = matched_slug
                    entry_port = self.entry.data.get(CONF_PORT, DEFAULT_PORT)
                    new_data = {**self.entry.data, CONF_ADDON_SLUG: matched_slug}
                    new_title = (
                        f"Webserver ({matched_slug})"
                        if self.entry.title == f"Webserver ({old_slug})"
                        else self.entry.title
                    )
                    self.hass.config_entries.async_update_entry(
                        self.entry,
                        data=new_data,
                        unique_id=f"{matched_slug}_{entry_port}",
                        title=new_title,
                    )
                    addon_info = await supervisor.addons.addon_info(self.addon_slug)

            state = (
                addon_info.state.value
                if hasattr(addon_info.state, "value")
                else str(addon_info.state)
            )
            data.update(
                {
                    "name": addon_info.name,
                    "version": addon_info.version,
                    "state": state,
                    "update_available": addon_info.update_available,
                    "slug": self.addon_slug,
                    "ip_address": (
                        str(addon_info.ip_address) if addon_info.ip_address else None
                    ),
                }
            )

            # 2. SSL Expiry Check
            options = addon_info.options or {}
            ssl_enabled = options.get("ssl", False)
            data["ssl_enabled"] = ssl_enabled
            if ssl_enabled:
                certfile = options.get("certfile")
                if certfile:
                    cert_path = f"/ssl/{certfile}"
                    try:
                        expiry = await self.hass.async_add_executor_job(
                            get_cert_expiry, cert_path
                        )
                        if expiry:
                            data["ssl_expiry"] = expiry
                            now = datetime.now(UTC) if expiry.tzinfo else datetime.now()
                            data["ssl_days_remaining"] = (expiry - now).days
                    except Exception as err:
                        _LOGGER.debug("Could not read cert file: %s", err)

            # 3. Webserver Stats (if running)
            if data["state"] == "started":
                await self._fetch_webserver_stats(data)
                await self._fetch_addon_logs(data)

            return data
        except (TimeoutError, aiohttp.ClientError, SupervisorError) as err:
            raise UpdateFailedUnreachable(
                f"Error updating Webserver App data: {type(err).__name__}: {err}"
            ) from err
        except Exception as err:
            raise UpdateFailed(f"Error updating Webserver App data: {err}") from err

    async def _fetch_webserver_stats(self, data: dict[str, Any]) -> None:
        """Fetch stats from the webserver's status endpoint."""
        # We prioritize the ip_address provided by Supervisor over the generic slug hostname.
        hostname = data.get("ip_address") or self.addon_slug.replace("_", "-")

        try:
            async with asyncio.timeout(5):
                async with aiohttp.ClientSession() as session:
                    if "nginx" in self.addon_slug:
                        # Nginx (port 8080 as configured in nginx.sh)
                        async with session.get(
                            f"http://{hostname}:8080/nginx_status", ssl=False
                        ) as resp:
                            if resp.status == 200:
                                text = await resp.text()
                                # Active connections: 291
                                # server accepts handled requests
                                #  16630948 16630948 31070465
                                # Reading: 6 Writing: 179 Waiting: 106
                                lines = text.splitlines()
                                data["active_connections"] = int(
                                    lines[0].split(":")[1].strip()
                                )
                                req_line = lines[2].split()
                                data["total_handled_requests"] = int(req_line[2])
                                data["webserver_type"] = "nginx"

                                # Parse Nginx detailed states if present
                                for line in lines:
                                    if line.startswith("Reading:"):
                                        parts = line.split()
                                        if len(parts) >= 6:
                                            data["nginx_reading"] = int(parts[1])
                                            data["nginx_writing"] = int(parts[3])
                                            data["nginx_waiting"] = int(parts[5])
                    else:
                        # Apache
                        urls_to_try = [
                            f"http://{hostname}/server-status?auto",
                            f"http://{hostname}:8099/server-status?auto",
                        ]
                        for url in urls_to_try:
                            try:
                                async with session.get(
                                    url, ssl=False, allow_redirects=True
                                ) as resp:
                                    if resp.status == 200:
                                        text = await resp.text()
                                        for line in text.splitlines():
                                            if line.startswith("Total Accesses:"):
                                                data["total_accesses"] = int(
                                                    line.split(":")[1]
                                                )
                                            elif line.startswith("CPULoad:"):
                                                data["cpu_load"] = float(
                                                    line.split(":")[1]
                                                )
                                            elif line.startswith("BusyWorkers:"):
                                                data["active_connections"] = int(
                                                    line.split(":")[1]
                                                )
                                            elif line.startswith("IdleWorkers:"):
                                                data["apache_idle_workers"] = int(
                                                    line.split(":")[1]
                                                )
                                            elif line.startswith("BytesPerSec:"):
                                                data["apache_bytes_per_sec"] = float(
                                                    line.split(":")[1]
                                                )
                                            elif line.startswith("ReqPerSec:"):
                                                data["apache_req_per_sec"] = float(
                                                    line.split(":")[1]
                                                )
                                            elif line.startswith("Uptime:"):
                                                data["apache_uptime"] = int(
                                                    line.split(":")[1]
                                                )
                                        data["webserver_type"] = "apache"
                                        break
                            except Exception as e:
                                _LOGGER.debug("Stats fetch failed for %s: %s", url, e)
                                continue
        except Exception as err:
            _LOGGER.debug(
                "Could not fetch webserver stats for %s: %s", self.addon_slug, err
            )

    async def _fetch_addon_logs(self, data: dict[str, Any]) -> None:
        """Fetch and parse addon logs for errors."""
        supervisor = get_supervisor_client(self.hass)
        try:
            addon_logs_fn = getattr(supervisor.addons, "addon_logs", None)
            if addon_logs_fn is None:
                return
            async with asyncio.timeout(5):
                logs = await addon_logs_fn(self.addon_slug)
            error_lines = []
            warning_lines = []
            for line in logs.splitlines():
                if line in self._dismissed_logs:
                    continue
                lower_line = line.lower()
                if "error" in lower_line:
                    error_lines.append(line)
                elif (
                    "warning" in lower_line
                    or "warn " in lower_line
                    or "warn:" in lower_line
                ):
                    warning_lines.append(line)

            data["log_errors"] = len(error_lines)
            data["log_errors_list"] = error_lines[-10:]  # Keep last 10
            data["log_warnings"] = len(warning_lines)
            data["log_warnings_list"] = warning_lines[-10:]  # Keep last 10

            # 4. PHP Version (Optional)
            if data["state"] == "started":
                await self._fetch_php_version(data)
        except Exception as err:
            _LOGGER.debug("Error fetching addon logs: %s", err)

    async def _fetch_php_version(self, data: dict[str, Any]) -> None:
        """Fetch PHP version from the addon."""
        # For now, we omit this as it requires a specific endpoint in the addon.
        # But we could check if it's available in the addon_info or via a /phpversion.php file.
        pass
