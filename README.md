<!-- readme:header-start -->
<!-- ha-marketplace:exclude-start -->
<p align="center">
  <img src="https://opengraph.githubassets.com/1/FaserF/ha-webserver" alt="Webserver App Banner" width="100%">
</p>
<!-- ha-marketplace:exclude-end -->

# Webserver App

<!-- ha-marketplace:exclude-start -->
[![CI](https://img.shields.io/github/actions/workflow/status/FaserF/ha-webserver/ci.yml?label=CI&style=flat-square)](https://github.com/FaserF/ha-webserver/actions/workflows/ci.yml)
[![Downloads](https://img.shields.io/github/downloads/FaserF/ha-webserver/latest/webserver_app.zip?label=Downloads&style=flat-square)](https://github.com/FaserF/ha-webserver/releases)
[![GitHub Release](https://img.shields.io/github/v/release/FaserF/ha-webserver?style=flat-square)](https://github.com/FaserF/ha-webserver/releases)
[![License](https://img.shields.io/github/license/FaserF/ha-webserver?style=flat-square)](LICENSE)
[![Home Assistant Marketplace](https://img.shields.io/badge/HA-Marketplace-blue?style=flat-square)](https://my.home-assistant.io/redirect/marketplace_repository/?repository=FaserF/ha-webserver&category=integration)
[![Add to Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=webserver_app)
[![Documentation](https://img.shields.io/badge/docs-Documentation-blue?style=flat-square)](https://faserf.github.io/ha-webserver/)
<!-- ha-marketplace:exclude-end -->

HA integration to interact with webserver HA Apps (Apache2,nginx) for FaserF/hassio-addons

## 🧭 Quick Links

[📖 Docs](https://faserf.github.io/ha-webserver/) · [🚀 Quickstart](#-quickstart) · [📦 Installation](#-installation) · [🐛 Issues](https://github.com/FaserF/ha-webserver/issues) · [🏠 All HA Projects](https://faserf.github.io/hassio-addons/store/) · [🤝 Contributing](#-contributing) · [❤️ Support](#-support-this-project) · [📄 License](#-license)
<!-- readme:header-end -->

<!-- readme:docs-start -->
## 📖 Website, Live Demo & Documentation

> Explore the documentation at **[https://faserf.github.io/ha-webserver/](https://faserf.github.io/ha-webserver/)** — configuration guides, usage examples, and troubleshooting.

[🛡️ Security](https://faserf.github.io/ha-webserver/security/)
<!-- readme:docs-end -->

<!-- readme:auto-start -->

## 🏗️ Overview

HA integration to interact with webserver HA Apps (Apache2,nginx) for FaserF/hassio-addons

- **Home Assistant Domain:** `webserver_app` (`local_polling`)

## 📋 Prerequisites

- Home Assistant `2025.1.0+`
- HACS / Home Assistant Marketplace (recommended) or manual copy

## 🚀 Quickstart

1. Install via **Home Assistant Marketplace** or copy `custom_components/webserver_app` into your HA `/config/custom_components/`.
2. Restart Home Assistant.
3. Go to **Settings → Devices & Services → Add Integration** and select **Webserver App**.

## ⚙️ Configuration

| Key | Scope | Type | Description |
| :--- | :--- | :--- | :--- |
| `addon_slug` | `config:user` | `string/auto` | Addon Slug |
| `port` | `config:user` | `string/auto` | Local Port |
| `privacy_accepted` | `config:privacy` | `string/auto` | I understand and accept this data processing |
| `sentinel_issues_opt_in` | `config:privacy` | `string/auto` | Optional: Share redacted error & diagnostic reports via HA Sentinel |
| `sentinel_analytics_opt_in` | `config:privacy` | `string/auto` | Optional: Share anonymous usage counters via HA Sentinel |
| `update_interval` | `options:init` | `option` | Update Interval (minutes) |

## 🔌 Integrations & Protocols

| Integration | Protocol | Description |
| :--- | :--- | :--- |
| **Home Assistant Supervisor / Core** | `native` | Standardized `faserf-ha-templates` / `faserf-addon-sdk` lifecycle & repairs |

## 🛠️ Troubleshooting

- `cannot_connect`: Failed to connect to webserver add-on. Make sure the add-on is installed and started.
- `invalid_auth`: Invalid authentication credentials.
- `invalid_url`: Invalid URL format.
- `no_results`: No matching results found. Please adjust your search.
- `privacy_required`: Please confirm the data processing notice to continue.
- `timeout`: Connection timed out. Please try again.
- `unknown`: Unexpected error occurred.

<!-- readme:auto-end -->

<!-- readme:install-start -->
<!-- ha-marketplace:exclude-start -->
## 📦 Installation

### Home Assistant Marketplace (fka HACS) (Recommended)

1. Open **Home Assistant Marketplace** (or **HACS**) in Home Assistant.
2. Search for **ha-webserver** (or add `https://github.com/FaserF/ha-webserver` as a custom repository).
3. Download the integration and restart Home Assistant.
4. Add the integration via **Settings → Devices & Services → Add Integration** (`webserver_app`).

> 💡 **Browse all FaserF Home Assistant integrations & add-ons:** [https://faserf.github.io/hassio-addons/store/](https://faserf.github.io/hassio-addons/store/)

<!-- ha-marketplace:exclude-end -->
<!-- readme:install-end -->

<!-- readme:ecosystem-start -->
## 🌐 FaserF Ecosystem

This integration works together with these FaserF Home Assistant companions (browse all in the **[Unified HA Store](https://faserf.github.io/hassio-addons/store/)**):

| Companion | Type | Links |
| :--- | :--- | :--- |
| **Apache2** — Apache2 webserver app | HA App (Add-on) | [Store Page](https://faserf.github.io/hassio-addons/store/apache2/) · [YAML Configurator](https://faserf.github.io/hassio-addons/demo/?addon=apache2) · [Open in HA](https://my.home-assistant.io/redirect/supervisor_addon/?addon=605cee21_apache2) |
| **Apache2 Minimal** — Apache2 Minimal app | HA App (Add-on) | [Store Page](https://faserf.github.io/hassio-addons/store/apache2-minimal/) · [YAML Configurator](https://faserf.github.io/hassio-addons/demo/?addon=apache2-minimal) · [Open in HA](https://my.home-assistant.io/redirect/supervisor_addon/?addon=605cee21_apache2-minimal) |
| **Apache2 Minimal with MariaDB Client** — Apache2 Minimal + MariaDB app | HA App (Add-on) | [Store Page](https://faserf.github.io/hassio-addons/store/apache2-minimal-mariadb/) · [YAML Configurator](https://faserf.github.io/hassio-addons/demo/?addon=apache2-minimal-mariadb) · [Open in HA](https://my.home-assistant.io/redirect/supervisor_addon/?addon=605cee21_apache2-minimal-mariadb) |
| **NGINX** — NGINX webserver app | HA App (Add-on) | [Store Page](https://faserf.github.io/hassio-addons/store/nginx/) · [YAML Configurator](https://faserf.github.io/hassio-addons/demo/?addon=nginx) · [Open in HA](https://my.home-assistant.io/redirect/supervisor_addon/?addon=605cee21_nginx) |

[Store Listing](https://faserf.github.io/hassio-addons/store/ha-webserver/) · [Browse All HA Apps & Integrations](https://faserf.github.io/hassio-addons/store/) · [Optional: HA Sentinel Docs](https://faserf.github.io/ha-sentinel/)
<!-- readme:ecosystem-end -->

<!-- readme:support-start -->
## ❤️ Support This Project

> I maintain this project in my **free time** — bug hunting, new features, and testing on real hardware. Every donation helps keep open-source projects independent and 100% free.

<div align="center">

[![GitHub Sponsors](https://img.shields.io/badge/Sponsor%20on-GitHub-%23EA4AAA?style=for-the-badge&logo=github-sponsors&logoColor=white)](https://github.com/sponsors/FaserF)&nbsp;&nbsp;
[![PayPal](https://img.shields.io/badge/Donate%20via-PayPal-%2300457C?style=for-the-badge&logo=paypal&logoColor=white)](https://paypal.me/FaserF)

</div>

More sponsorship options: [https://github.com/sponsors/FaserF](https://github.com/sponsors/FaserF)
<!-- readme:support-end -->

<!-- readme:footer-start -->
## 🤝 Contributing

Contributions, issues, and feature requests are welcome via the [issues page](https://github.com/FaserF/ha-webserver/issues).

## 📄 License

Distributed under the [MIT License](LICENSE).
<!-- readme:footer-end -->
