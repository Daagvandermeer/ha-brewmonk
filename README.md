# Brew Monk for Home Assistant

🇬🇧 English · 🇳🇱 [Nederlands](README.nl.md)

Unofficial integration that brings the **Brew Monk Wi-Fi Hydrometer** and **Brew Monk Wi-Fi kettles** into Home Assistant through your myBrewMonk account (mybrewmonk.eu).

> Brew Monk has no public API. This integration signs in like a browser and reads the website's pages and the CSV export of your fermentation. If Brew Monk changes the website, the integration may stop working.

## Sensors

### Hydrometer

| Sensor | Source |
|---|---|
| Specific gravity (SG) | latest measurement of the most recent fermentation |
| Plato | converted from SG |
| Temperature (°C) | latest measurement |
| Battery voltage (V) / Battery (%) | latest measurement; % is an estimate (3.30–4.15 V) |
| Last measurement | time of the latest measurement |
| Fermentation | name of the most recent fermentation, with id, start date and number of measurements as attributes |
| WiFi quality, Firmware | Equipment page |

### Kettle (e.g. B-40)

| Entity | Source |
|---|---|
| Connectivity (online/offline) | Equipment page, with the Wi-Fi network as attribute |
| Rated power (W), Network, WiFi quality, Firmware | Equipment page |

### Live brewing (on the kettle device)

Read from the *Brewing* page every 30 seconds while a brew is running (every 5 minutes otherwise).

| Entity | Example |
|---|---|
| Brewing (on/off), Heating element (on/off) | on / off |
| Brew status | idle, brewing, paused |
| Brew recipe | MidwinterDaags |
| Kettle temperature, Target temperature | 68.0 °C / 68 °C |
| Heating power | 1800 W |
| Current step, Next step | MASH - Alfa & Beta amylase |
| Step number (total as attribute) | 3 (of 11) |
| Step time left | 88 min |

## Installation via HACS

1. HACS → menu (⋮) → **Custom repositories** → URL of this repository, type **Integration**.
2. Install **Brew Monk** and restart Home Assistant.
3. Settings → Devices & services → **Add integration** → *Brew Monk* → sign in with your myBrewMonk credentials.

You can change the update interval via **Configure** (default 15 minutes, matching how often the hydrometer reports).

## Manual installation

Copy `custom_components/brewmonk` to `config/custom_components/` and restart Home Assistant.

## Limitations

- The hydrometer only sends data to the platform during an active fermentation. Without one, the sensors keep their last value; check *Last measurement* to see how old it is.
- Live brewing values are only available while a brew session runs; outside a session they are *unknown*. The Brewing page doesn't say which kettle is brewing, so these entities are attached to the first kettle on the account.
- Supports one hydrometer per account. The CSV export doesn't say which hydrometer the data comes from.
- The raw measurements contain outliers, for example when the hydrometer is out of the liquid or not yet calibrated. Nothing is filtered out.

## License

MIT, see [LICENSE](LICENSE).
