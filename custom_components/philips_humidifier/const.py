from __future__ import annotations

from typing import Final

DOMAIN: Final = "philips_humidifier"

CONF_DEVICE_ID: Final = "device_id"
CONF_LOCAL_KEY: Final = "local_key"
CONF_SCAN_INTERVAL: Final = "scan_interval"

DEFAULT_NAME: Final = "Philips Humidifier"
DEFAULT_SCAN_INTERVAL: Final = 30
MIN_SCAN_INTERVAL: Final = 10
MAX_SCAN_INTERVAL: Final = 300

TUYA_PROTOCOL_VERSION: Final = 3.3

DP_POWER: Final = "1"
DP_OPERATING_MODE: Final = "6"
DP_CURRENT_TEMPERATURE: Final = "10"
DP_CURRENT_HUMIDITY: Final = "14"
DP_COUNTDOWN_STATUS: Final = "19"
DP_TIMER_HOURS: Final = "20"
DP_TIMER_MINUTES: Final = "22"
DP_CHILD_LOCK: Final = "29"
DP_FILTER_REMAINING: Final = "101"
DP_FILTER_LIFETIME: Final = "102"
DP_TARGET_HUMIDITY: Final = "103"
DP_LIGHT_MODE: Final = "104"
DP_STATUS_105: Final = "105"  # read-only; always true so far, purpose unknown
DP_LIGHT_BRIGHTNESS: Final = "106"
DP_SOUND: Final = "107"
DP_CONTINUOUS_MONITOR: Final = "108"
DP_MIN_HUMIDITY: Final = "109"
DP_RUNTIME_A: Final = "111"
DP_RUNTIME_B: Final = "112"
DP_FILTER_DRY: Final = "113"
DP_UNKNOWN_115: Final = "115"  # writable; no visible effect in the app
# Minutes since the tank ran dry; 0 while water is present.
DP_WATER_SHORTAGE: Final = "116"

LIGHT_OFF: Final = "light_off"
LIGHT_HUMIDITY: Final = "humid_mode"
LIGHT_AMBIENT_WARM: Final = "ambient_warm"
LIGHT_AMBIENT_DAWN: Final = "ambient_dawn"
LIGHT_AMBIENT_CALM: Final = "ambient_calm"
LIGHT_AMBIENT_BREATH: Final = "ambient_breath"

MODE_AUTO: Final = "Auto_mode"
MODE_SLEEP: Final = "Sleep_mode"
MODE_MEDIUM: Final = "Medium_mode"
MODE_HIGH: Final = "High_mode"

MANUFACTURER: Final = "Philips"
MODEL: Final = "HU5710/10"
