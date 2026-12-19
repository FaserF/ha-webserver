<!-- readme:header-start -->
<!-- ha-marketplace:exclude-start -->
<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=03a9f4&height=200&section=header&text=Webserver%20App&fontSize=44&fontColor=ffffff&fontAlignY=40&desc=HA%20integration%20to%20interact%20with%20webserver%20HA%20Apps%20%28Apache2%2Cnginx%29%20for%20FaserF/hassio-addons&descAlignY=68&descSize=18" alt="Webserver App Banner" width="100%">
</p>
<!-- ha-marketplace:exclude-end -->

# Webserver App

<!-- ha-marketplace:exclude-start -->
[![CI](https://github.com/FaserF/ha-webserver/actions/workflows/ci.yml/badge.svg)](https://github.com/FaserF/ha-webserver/actions/workflows/ci.yml)
[![Downloads (Current release)](https://img.shields.io/github/downloads/FaserF/ha-webserver/latest/webserver_app.zip?label=Downloads%20(Current%20release)&style=flat-square)](https://github.com/FaserF/ha-webserver/releases)
[![GitHub Release](https://img.shields.io/github/v/release/FaserF/ha-webserver?style=flat-square)](https://github.com/FaserF/ha-webserver/releases)
[![License](https://img.shields.io/github/license/FaserF/ha-webserver.svg?style=flat-square)](LICENSE)
[![Home Assistant Marketplace (fka HACS)](https://img.shields.io/badge/HA-Marketplace-blue.svg?style=flat-square)](https://my.home-assistant.io/redirect/marketplace_repository/?repository=FaserF/ha-webserver&category=integration)
[![Add to Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=webserver_app)
[![Documentation](https://img.shields.io/badge/docs-Astro_Starlight-blue.svg?style=flat-square)](https://faserf.github.io/ha-webserver/)
<!-- ha-marketplace:exclude-end -->

HA integration to interact with webserver HA Apps (Apache2,nginx) for FaserF/hassio-addons

## 🧭 Quick Links

| | | | |
| :--- | :--- | :--- | :--- |
| [📖 Docs](https://faserf.github.io/ha-webserver/) | [✨ Features](#-features) | [📦 Installation](#-installation) | [🐛 Issues](https://github.com/FaserF/ha-webserver/issues) |
| [🏠 All HA Projects](https://fabiseitz.de/ha) | [🤝 Contributing](#-contributing) | [❤️ Support](#-support-this-project) | [📄 License](#-license) |
<!-- readme:header-end -->

<!-- readme:docs-start -->
## 📖 Documentation & Guides

> Browse the interactive documentation UI at **[https://faserf.github.io/ha-webserver/](https://faserf.github.io/ha-webserver/)** — featuring full-text search, dark/light mode, configuration guides, and FAQ.

[🛡️ Security](https://faserf.github.io/ha-webserver/security/)
<!-- readme:docs-end -->

<!-- readme:custom-start -->
[![Downloads (Current release)](https://img.shields.io/github/downloads/FaserF/ha-webserver/latest/webserver_app.zip?label=Downloads%20(Current%20release)&style=flat-square)](https://github.com/FaserF/ha-webserver/releases)
<!-- ha-marketplace:exclude-end -->

A native, lightweight Home Assistant integration designed to monitor and manage Apache2 and Nginx webserver add-ons. Automatically track operational metrics, monitor SSL certificate expiration, parse error logs, and restart add-ons directly from your Home Assistant dashboard.

> [!IMPORTANT]
> **Repository Migration Notice**  
> This integration originally resided within the [FaserF/hassio-addons](https://github.com/FaserF/hassio-addons) repository. It has been migrated to this dedicated repository (`ha-webserver`) to facilitate cleaner release versioning, Home Assistant Marketplace (fka HACS) updates via release zips, and independent development.

---

---

## ❤️ Support This Project

> I maintain this integration in my **free time alongside my regular job** — bug hunting, new features, and testing on real hardware. Test devices cost money, and every donation helps me stay independent and free up more time for open-source work.
>
> Donations are completely voluntary — but the more support I receive, the less I depend on other income sources and the more time I can realistically invest into these GitHub projects. 💪

<div align="center">

[![GitHub Sponsors](https://img.shields.io/badge/Sponsor%20on-GitHub-%23EA4AAA?style=for-the-badge&logo=github-sponsors&logoColor=white)](https://github.com/sponsors/FaserF)&nbsp;&nbsp;

</div>

---

## 🔌 Recommended Hardware & Ecosystem Links

| Device / Service | Integration Use Case | Link |
| :--- | :--- | :--- |
| **Home Assistant Green & Offizielle Smart-Home-Hardware** | Empfohlene Hardware-Basis für lokale Home Assistant Integrationen | [Offizielle Geräte-Seite →](https://fabiseitz.de/go/ha-hardware) |
| **Home Assistant Connect ZBT-1 (Zigbee / Thread)** | Lokales Zigbee2MQTT, ZHA & Matter-over-Thread Funknetz | [Offizielle Geräte-Seite →](https://fabiseitz.de/go/ha-zigbee) |

---

## 🧭 Quick Links

| | | |
| :--- | :--- | :--- |
| [✨ Features](#-features) | [📦 Installation](#-installation) | [⚙️ Configuration](#️-configuration) |
| [🧱 Supported Add-ons](#-supported-add-ons) | [🧑‍💻 Development](#-development) | [📄 License](#-license) |

---

## ✨ Features

- **Automated Supervisor Discovery**:
  - Dynamically detects supported local add-ons via the Home Assistant Supervisor internal API.
  - Zero manual YAML configuration needed.
- **Comprehensive Telemetry Sensors**:
  - **Status**: Live operational tracker (`started`, `stopped`) with instant update notifications.
  - **Performance Stats**: Real-time extraction of active network connections, server load, total accesses, and handled HTTP requests.
  - **Detailed Webserver Metrics**: Optionally enable sensors for detailed Nginx connections (`Reading`, `Writing`, `Waiting`) or Apache2 status (`Idle Workers`, `Throughput` in B/s, `Request Rate` in req/s, and `Uptime`).
  - **Log Diagnostics**: Proactively scans and aggregates critical add-on logs for `ERROR` and `WARNING` patterns.
- **SSL Lifecycle Management**:
  - Automatically loads and analyzes active local certificates (e.g. via `/ssl/`).
  - Dedicated sensors expose absolute **SSL Expiration Date** alongside a countdown of **Remaining Valid Days**.
- **Control & Recovery**:
  - **Reload Button**: Native button entity allowing immediate restarts of add-on containers straight from the entity detail view.
  - **Log Reset Button**: Easily clear/dismiss accumulated log errors and warnings from the entities.
- **Advanced Observability**:
  - Fully supports downloading JSON state maps directly inside Home Assistant via native **Diagnostics** integration.

---

## 🧱 Supported Add-ons

| Add-on Variant | Supported Internal Slugs |
| :--- | :--- |
| **[Apache2](https://github.com/FaserF/hassio-addons/tree/master/apache2)** | `apache2`, `apache2-edge` |
| **[Apache2 Minimal](https://github.com/FaserF/hassio-addons/tree/master/apache2-minimal)** | `apache2-minimal`, `apache2-minimal-edge` |
| **[Apache2 Minimal with MariaDB](https://github.com/FaserF/hassio-addons/tree/master/apache2-minimal-mariadb)** | `apache2-minimal-mariadb`, `apache2-minimal-mariadb-edge` |
| **[Nginx](https://github.com/FaserF/hassio-addons/tree/master/nginx)** | `nginx`, `nginx-edge` |

---

<!-- ha-marketplace:exclude-start -->
## 📦 Installation

### Home Assistant Marketplace (fka HACS) (Recommended)

1. Open **Home Assistant Marketplace (fka HACS)** inside Home Assistant.
2. Click the three dots in the top right corner and select **Custom repositories**.
3. Add `FaserF/ha-webserver` as an **Integration** repository.
4. Search for **Webserver App** and click **Download**.
5. Restart Home Assistant.

---
<!-- ha-marketplace:exclude-end -->

## ⚙️ Configuration

Click the button below to start configuring the integration instantly:


Alternatively, go to **Settings > Devices & Services**, click **Add Integration**, search for **Webserver App**, and select your add-on variant.

---

## 🧑‍💻 Development

### Setup Environment

This integration is developed using standard Home Assistant custom component testing tooling.

```bash
# Clone the repository
git clone https://github.com/FaserF/ha-webserver.git
cd ha-webserver
```

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
<!-- readme:custom-end -->

<!-- readme:install-start -->
<!-- ha-marketplace:exclude-start -->
## 📦 Installation

### Home Assistant Marketplace (fka HACS) (Recommended)

1. Open **Home Assistant Marketplace** (or **HACS**) in Home Assistant.
2. Search for **ha-webserver** (or add `https://github.com/FaserF/ha-webserver` as a custom repository).
3. Download the integration and restart Home Assistant.
4. Add the integration via **Settings → Devices & Services → Add Integration** (`webserver_app`).

> 💡 **Browse all FaserF Home Assistant integrations & add-ons:** [https://fabiseitz.de/ha](https://fabiseitz.de/ha)

<!-- ha-marketplace:exclude-end -->
<!-- readme:install-end -->

<!-- readme:support-start -->
## ❤️ Support This Project

> I maintain this project in my **free time** — bug hunting, new features, and testing on real hardware. Every donation helps keep open-source projects independent and 100% free.

<div align="center">

[![GitHub Sponsors](https://img.shields.io/badge/Sponsor%20on-GitHub-%23EA4AAA?style=for-the-badge&logo=github-sponsors&logoColor=white)](https://github.com/sponsors/FaserF)&nbsp;&nbsp;
[![PayPal](https://img.shields.io/badge/Donate%20via-PayPal-%2300457C?style=for-the-badge&logo=paypal&logoColor=white)](https://paypal.me/FaserF)

</div>

More sponsorship options: [https://fabiseitz.de/sponsor.html](https://fabiseitz.de/sponsor.html)
<!-- readme:support-end -->

<!-- readme:footer-start -->
## 🤖 Autonomous Agent Commands

Interact with `faserf-hermes-agent[bot]` in issues and pull requests:

- `@faserf-hermes-agent review` — Request an on-demand automated code review.
- `@faserf-hermes-agent resolve` — Request autonomous investigation and bugfix PR generation.
- `@faserf-hermes-agent help` — Display supported commands and capabilities.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome via the [issues page](https://github.com/FaserF/ha-webserver/issues).

## 📄 License

Distributed under the [MIT License](LICENSE).
<!-- readme:footer-end -->
