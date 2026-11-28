# Philips HU5710 Home Assistant Integration

Local Home Assistant integration for the Philips HU5710/10 humidifier
(Philips Smart Home / 飞利浦智慧家 App).

The humidifier uses the Tuya 3.3 LAN protocol. The known Philips local CoAP
integration does not apply to this model, and the Philips cloud protocol is
encrypted twice at the application layer. This integration therefore talks
directly to `TCP 6668` and does not depend on the Philips cloud.

> **Tested against**: Home Assistant 2026.11, Python 3.14, `tinytuya==1.21.1`
> (see `manifest.json` for the pinned version), device software HU5710/10 with
> Wi-Fi module v1.2.4 / MCU v0.4.7.

## Features

| Platform | Entities |
| --- | --- |
| `humidifier` | Power on/off, current humidity, target humidity (20–70 %) |
| `select` | Operating mode (Auto / Sleep), light mode (Humidity, four ambient scenes, Off), light brightness (Off / Dim / Bright) |
| `sensor` | Temperature, filter remaining %, filter lifetime (diagnostic), operating mode (diagnostic, disabled by default) |
| `switch` | Child lock, sound, continuous monitoring, filter dry mode |

All writes are sent over the local network and confirmed by re-reading the
device state. Selecting a light mode while the brightness is Off also sets the
brightness back to Bright, otherwise the device would keep the light dark.

## Installation

The integration is laid out as a Home Assistant Marketplace (formerly HACS)
compatible repository: `hacs.json` in the root and the integration under
`custom_components/philips_humidifier` with a `version` in its manifest.

### Marketplace / HACS custom repository

Marketplace and HACS install from GitHub, so the repository must be published
first. Custom repositories must be public: the GitHub connection Marketplace
uses only reads public information.

1. Create an empty public GitHub repository and push this project to it:

   ```bash
   git init
   git add .
   git commit -m "Philips HU5710 local integration"
   git branch -M main
   git remote add origin git@github.com:<user>/<repo>.git
   git push -u origin main
   ```

   `.gitignore` excludes captured HAR files, APKs and other development
   artifacts, so they are not published.

2. In Home Assistant open **Settings → Devices & services → Add integration →
   Marketplace** and connect your GitHub account (device-code flow; no password
   is entered in Home Assistant).
3. In Marketplace choose **Add custom repository**, enter `<user>/<repo>` and
   select the **Integration** category.
4. Install **Philips Humidifier Local** and restart Home Assistant.
5. Add the integration under **Settings → Devices & services**.

Marketplace follows the default branch for custom repositories, so a later
`git push` shows up as an update on the repository's update entity. No GitHub
release is required; tags/releases are optional.

### HACS (custom repository)

1. HACS → Integrations → ⋮ → Custom repositories.
2. Add this repository URL with category **Integration**.
3. Install **Philips Humidifier Local**, then restart Home Assistant.

### Manual

1. Copy `custom_components/philips_humidifier` into the Home Assistant
   `config/custom_components` directory.
2. Restart Home Assistant.
3. Open **Settings → Devices & services → Add integration**.
4. Search for **Philips Humidifier Local**.
5. Enter the humidifier IP address, Tuya device ID, and Local Key.

A DHCP reservation is recommended because the integration uses a fixed host.

## 中文说明

推荐通过 Marketplace（原 HACS）安装，它会从 GitHub 仓库拉取并自动检查更新：

1. 先把本项目推送到一个**公开**的 GitHub 仓库（Marketplace 的自定义仓库只读取公开信息）：
   ```bash
   git init
   git add .
   git commit -m "Philips HU5710 local integration"
   git branch -M main
   git remote add origin git@github.com:<你的用户名>/<仓库名>.git
   git push -u origin main
   ```
2. Home Assistant → **设置 → 设备与服务 → 添加集成 → Marketplace**，按提示连接 GitHub（设备码登录，不需要在 HA 中输入密码）。
3. 在 Marketplace 中选择**添加自定义仓库**，填写 `<用户名>/<仓库名>`，类别选 **Integration**。
4. 安装 **Philips Humidifier Local**，重启 Home Assistant。
5. 再到 **设置 → 设备与服务 → 添加集成** 搜索 Philips Humidifier Local，填写设备信息。

之后每次 `git push` 到默认分支，Marketplace 的更新实体会提示升级，无需手动复制文件。
不想用 Marketplace 时，也可以把 `custom_components/philips_humidifier` 目录手动复制到
HA 的 `config/custom_components/` 下再重启。

建议在路由器中为加湿器设置 DHCP 静态租约，否则 IP 变化后需要重新配置。
Local Key 属于敏感信息，只保存在 Home Assistant 的配置条目中，诊断信息会自动隐藏。

## Getting the device ID and Local Key

The device ID is a 20+ character identifier returned by the Tuya cloud. The
Local Key is a 16-character secret. Neither is printed by this integration.

Ways to obtain them:

- The Tuya IoT Cloud project associated with the device (`Device → Device
  information`), if the product is linked to your own cloud project.
- A one-time Android diagnostic run against the Philips Smart Home app while it
  is logged in (the method used to validate this integration). Treat the key as
  a password: do not paste it into issues, logs, or screenshots.

If the device is re-paired, the Local Key changes and must be updated in the
integration options.

## Troubleshooting

| Symptom | Cause |
| --- | --- |
| `cannot_connect` during setup | Wrong IP, device offline, or wrong Local Key/protocol version |
| Entities become unavailable | Device unreachable or key changed after re-pairing |
| Writes report an error but reads work | Device rejected the DP value; check **Settings → Logs** |

Enable debug logging with:

```yaml
logger:
  logs:
    custom_components.philips_humidifier: debug
```

## Known data points

| DP | Purpose |
| --- | --- |
| 1 | Power |
| 6 | Operating mode (`Auto_mode`, `Sleep_mode`) |
| 10 | Current humidity |
| 14 | Current temperature |
| 19 | Countdown / timer status |
| 29 | Child lock |
| 101 | Filter remaining percentage |
| 102 | Filter lifetime |
| 103 | Target humidity |
| 104 | Light mode (`humid_mode`, `ambient_warm`, `ambient_dawn`, `ambient_calm`, `ambient_breath`, `light_off`) |
| 105 | Read-only status; always `true` so far, purpose unconfirmed |
| 106 | Light brightness (`Off`, `Low`, `Bright`) |
| 107 | Sound |
| 108 | Continuous monitoring |
| 109 | Minimum target humidity |
| 111 / 112 | Runtime counters |
| 113 | Filter smart dry mode |
| 115 | Writable, but no visible effect in the app; not exposed |

Unknown DPS values are preserved in coordinator data and appear in downloaded
diagnostics. They are intentionally not exposed as writable controls until
their semantics are confirmed. The enum value sets below were verified by
writing each candidate to the device and reading it back:

- DP 6 operating mode: `Auto_mode`, `Sleep_mode`
- DP 104 light mode: `humid_mode` (Humidity), `ambient_warm` (Warm sunset),
  `ambient_dawn` (Orange dawn), `ambient_calm` (Clear blue sky),
  `ambient_breath` (Romantic gradient), `light_off` (Off)
- DP 106 light brightness: `Off`, `Low`, `Bright` (shown as Off / Dim / Bright, matching the app)

## Security

- The Local Key is stored in the Home Assistant config entry, not in this
  repository.
- Diagnostics redact the key.
- Captured `.har` files, diagnostic APKs, and hook tooling used during
  development are excluded via `.gitignore` and must not be published.
