# Brew Monk voor Home Assistant

🇬🇧 [English](README.md) · 🇳🇱 Nederlands

Onofficiële integratie die de **Brew Monk Wi-Fi Hydrometer** en **Brew Monk Wi-Fi-ketels** via je myBrewMonk-account (mybrewmonk.eu) in Home Assistant zet.

> Brew Monk heeft geen publieke API. Deze integratie logt in zoals een browser en leest de pagina's en de CSV-export van je vergisting. Als Brew Monk de website aanpast, kan de integratie stoppen met werken.

## Sensoren

### Hydrometer

| Sensor | Bron |
|---|---|
| Soortelijk gewicht (SG) | laatste meting van de nieuwste vergisting |
| Plato | omgerekend uit SG |
| Temperatuur (°C) | laatste meting |
| Batterijspanning (V) / Batterij (%) | laatste meting; % is een schatting (3,30–4,15 V) |
| Laatste meting | tijdstip van de laatste meting |
| Vergisting | naam van de nieuwste vergisting, met id, startdatum en aantal metingen als attributen |
| WiFi-kwaliteit, Firmware | pagina Equipment |

### Brouwketel (bijv. B-40)

| Entiteit | Bron |
|---|---|
| Verbinding (online/offline) | pagina Equipment, met het wifi-netwerk als attribuut |
| Vermogen (W), Netwerk, WiFi-kwaliteit, Firmware | pagina Equipment |

### Live brouwen (op het ketelapparaat)

Uitgelezen van de pagina *Brewing*: elke 30 seconden tijdens het brouwen, anders elke 5 minuten.

| Entiteit | Voorbeeld |
|---|---|
| Brouwen (aan/uit), Verwarmingselement (aan/uit) | aan / uit |
| Brouwstatus | niet aan het brouwen, brouwen, gepauzeerd |
| Brouwrecept | MidwinterDaags |
| Keteltemperatuur, Doeltemperatuur | 68,0 °C / 68 °C |
| Verwarmingsvermogen | 1800 W |
| Huidige stap, Volgende stap | MASH - Alfa & Beta amylase |
| Stapnummer (totaal als attribuut) | 3 (van 11) |
| Resterende staptijd | 88 min |

## Installatie via HACS

1. HACS → menu (⋮) → **Custom repositories** → URL van deze repository, type **Integration**.
2. Installeer **Brew Monk** en herstart Home Assistant.
3. Instellingen → Apparaten & diensten → **Integratie toevoegen** → *Brew Monk* → log in met je myBrewMonk-gegevens.

Je kunt het update-interval aanpassen via **Configureren** (standaard 15 minuten, gelijk aan hoe vaak de hydrometer meet).

## Handmatige installatie

Kopieer `custom_components/brewmonk` naar `config/custom_components/` en herstart Home Assistant.

## Beperkingen

- De hydrometer stuurt alleen data naar het platform tijdens een actieve vergisting. Zonder actieve vergisting blijven de sensoren op de laatste waarde staan; kijk naar *Laatste meting* om te zien hoe oud die is.
- Live brouwwaardes zijn er alleen tijdens een brouwsessie; daarbuiten staan ze op *onbekend*. De Brewing-pagina zegt niet welke ketel brouwt, dus deze entiteiten horen bij de eerste ketel van het account.
- Werkt met één hydrometer per account. De CSV-export zegt niet van welke hydrometer de data komt.
- De ruwe metingen bevatten uitschieters, bijvoorbeeld wanneer de hydrometer buiten de vloeistof ligt of nog niet is gekalibreerd. Er wordt niets weggefilterd.

## Licentie

MIT, zie [LICENSE](LICENSE).
