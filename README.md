# Philips HU5710 Home Assistant Integration

English | [简体中文](README.zh-CN.md)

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
| `binary_sensor` | Water shortage (tank run dry) |
| `select` | Operating mode (Auto / Sleep / Medium humidity / High humidity), light mode (Humidity, four ambient scenes, Off), light brightness (Off / Dim / Bright) |
| `sensor` | Humidity, filter remaining %, filter lifetime (diagnostic), operating mode (diagnostic, disabled by default), temperature (disabled by default) |
| `switch` | Child lock, sound, continuous monitoring, filter dry mode |

All writes are sent over the local network and confirmed by re-reading the
device state. Selecting a light mode while the brightness is Off also sets the
brightness back to Bright, otherwise the device would keep the light dark.

## Installation

The integration is laid out as a Home Assistant Marketplace (formerly HACS)
compatible repository: `hacs.json` in the root and the integration under
`custom_components/philips_humidifier` with a `version` in its manifest.

### Marketplace / HACS custom repository

The repository is published at
`https://github.com/mmxxooyy/ha-philips-humidifier`. Custom repositories must
be public, because the GitHub connection used by Marketplace only reads public
information.

1. In Home Assistant open **Settings → Devices & services → Add integration →
   Marketplace** and connect your GitHub account (device-code flow; no password
   is entered in Home Assistant).
2. In Marketplace choose **Add custom repository**, enter
   `mmxxooyy/ha-philips-humidifier` and select the **Integration** category.
3. Install **Philips Humidifier Local** and restart Home Assistant.
4. Add the integration under **Settings → Devices & services**.

Marketplace follows the default branch for custom repositories, so a new push
to the default branch shows up as an update on the repository's update entity.
No GitHub release is required; tags/releases are optional.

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

## Getting the device ID and Local Key

The device ID is a 20+ character identifier returned by the Tuya cloud. The
Local Key is a 16-character secret. Neither is printed by this integration.

Ways to obtain them:

- The Tuya IoT Cloud project associated with the device (`Device → Device
  information`), if the product is linked to your own cloud project.
- A one-time Android diagnostic run against the Philips Smart Home app while it
  is logged in (the method used to validate this integration). Treat the key as
  a password: do not paste it into issues, logs, or screenshots.

If the device is re-paired, the Local Key changes: remove the integration
entry and add it again with the new key. Entity IDs are preserved as long as
the entry name stays the same.

## Example scripts and automations

The actions live in scripts; the automations only supply the time trigger.
This keeps the same routines callable from automations, dashboard buttons and
the Home app. The examples turn the humidifier on at 20:00 (auto mode, 60 %
target, humidity light at Low), switch it to Sleep with the light off at
23:00, and turn it off at 07:30. Adjust the entity IDs to match your
installation.

### Scripts (the actions)

```yaml
# scripts.yaml
turn_on_philips_humidifier:
  alias: Turn on Philips humidifier
  mode: single
  sequence:
    - action: humidifier.turn_on
      target:
        entity_id: humidifier.philips_humidifier
    - delay: "00:00:02"
    - action: humidifier.set_humidity
      target:
        entity_id: humidifier.philips_humidifier
      data:
        humidity: 60
    - action: select.select_option
      target:
        entity_id: select.philips_humidifier_operating_mode
      data:
        option: auto
    - action: select.select_option
      target:
        entity_id: select.philips_humidifier_light_mode
      data:
        option: humidity
    - action: select.select_option
      target:
        entity_id: select.philips_humidifier_light_brightness
      data:
        option: low

set_sleep_philips_humidifier:
  alias: Set Philips humidifier to sleep
  mode: single
  sequence:
    - action: select.select_option
      target:
        entity_id: select.philips_humidifier_operating_mode
      data:
        option: sleep
    - action: select.select_option
      target:
        entity_id: select.philips_humidifier_light_mode
      data:
        option: "off"
    - action: select.select_option
      target:
        entity_id: select.philips_humidifier_light_brightness
      data:
        option: "off"

turn_off_philips_humidifier:
  alias: Turn off Philips humidifier
  mode: single
  sequence:
    - action: humidifier.turn_off
      target:
        entity_id: humidifier.philips_humidifier
```

### Automations (timing only)

```yaml
# automations.yaml
- alias: Philips humidifier 20:00 on
  triggers:
    - trigger: time
      at: "20:00:00"
  actions:
    - action: script.turn_on_philips_humidifier
  mode: single

- alias: Philips humidifier 23:00 sleep
  triggers:
    - trigger: time
      at: "23:00:00"
  actions:
    - action: script.set_sleep_philips_humidifier
  mode: single

- alias: Philips humidifier 07:30 off
  triggers:
    - trigger: time
      at: "07:30:00"
  actions:
    - action: script.turn_off_philips_humidifier
  mode: single
```

Notes:

- Set the light mode before the brightness: choosing a mode while the
  brightness is Off restores Bright first, so the brightness step must come
  last to end up with Low.
- The device sets the target humidity to 70 % when Sleep mode is selected.
- Quote `off` in `option:` (`option: "off"`). Unquoted `off` is parsed as the
  boolean `false`, and the call fails with `option "False" is invalid`.
- The HomeKit integration exposes `script` entities as activate-only switches.
  Include the three scripts individually (not the whole `script` domain) to
  trigger them from the Home app.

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
| 6 | Operating mode (`Auto_mode`, `Sleep_mode`, `Medium_mode`, `High_mode`) |
| 10 | Current temperature |
| 14 | Current humidity |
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
| 116 | Minutes since the tank ran dry; 0 while water is present, counts up while empty |

Unknown DPS values are preserved in coordinator data and appear in downloaded
diagnostics. They are intentionally not exposed as writable controls until
their semantics are confirmed. The enum value sets below were verified by
writing each candidate to the device and reading it back:

- DP 6 operating mode: `Auto_mode`, `Sleep_mode`, `Medium_mode`, `High_mode`
- DP 104 light mode: `humid_mode` (Humidity), `ambient_warm` (Warm sunset),
  `ambient_dawn` (Orange dawn), `ambient_calm` (Clear blue sky),
  `ambient_breath` (Romantic gradient), `light_off` (Off)
- DP 106 light brightness: `Off`, `Low`, `Bright` (shown as Off / Dim / Bright, matching the app)

## Security

The Local Key is stored in the Home Assistant config entry, not in this
repository, and diagnostics redact it.
