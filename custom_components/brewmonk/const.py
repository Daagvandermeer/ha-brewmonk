"""Constants for the Brew Monk integration."""

DOMAIN = "brewmonk"
BASE_URL = "https://mybrewmonk.eu"

CONF_SCAN_INTERVAL = "scan_interval"
DEFAULT_SCAN_INTERVAL = 15  # minutes; matches the hydrometer reporting interval (~15 min)
MIN_SCAN_INTERVAL = 1

# Live brew page (/brew): the site itself refreshes it about every 30 s
BREW_ACTIVE_INTERVAL = 30  # seconds, while a brew session is running
BREW_IDLE_INTERVAL = 300  # seconds, while no brew is running

MANUFACTURER = "Brew Monk"
