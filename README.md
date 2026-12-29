# ZTE Kids Integration for Home Assistant

[![GitHub Release](https://img.shields.io/github/v/release/jkaberg/hass-zte-kids)](https://github.com/jkaberg/hass-zte-kids/releases/latest)
[![Marketplace Custom](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace/#custom-repositories)
[![Validate](https://github.com/jkaberg/hass-zte-kids/actions/workflows/validate.yml/badge.svg)](https://github.com/jkaberg/hass-zte-kids/actions/workflows/validate.yml)
[![Quality](https://github.com/jkaberg/hass-zte-kids/actions/workflows/quality.yml/badge.svg)](https://github.com/jkaberg/hass-zte-kids/actions/workflows/quality.yml)
[![License](https://img.shields.io/github/license/jkaberg/hass-zte-kids)](LICENSE)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-support-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/jkaberg)

Home Assistant custom integration for ZTE Kids watches.

## Installation

### Option 1: Marketplace (recommended)

The [Marketplace](https://www.home-assistant.io/integrations/marketplace/) is built into Home Assistant 2026.11 and newer. It was previously known as HACS.

[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=jkaberg&repository=hass-zte-kids&category=integration)

1. Click the button above and confirm adding the repository. The Marketplace asks you to connect a GitHub account if you haven't already.
2. Select **Install**, check the version and select **Install** again.
3. The setup page for `ZTE Kids` opens when the installation is done. If it doesn't, restart Home Assistant if it asks for it, then go to **Settings > Devices & services > Add integration** and search for `ZTE Kids`.

If the button doesn't work, add the repository by hand and continue from step 2:

1. Go to **Settings > Marketplace** and select **Add from link** in the upper-right corner.
2. Enter `https://github.com/jkaberg/hass-zte-kids` and select **Add**.
3. Open `ZTE Kids` from the list.

> [!NOTE]
> The integration is [waiting for review](https://github.com/hacs/default/pull/16575) to be included in the Marketplace catalog. Until then it doesn't show up in the search before the repository is added as above.

<details>
<summary>Home Assistant 2026.10 or older (HACS)</summary>

Requires [HACS](https://hacs.xyz/docs/use/) to be installed.

1. Open HACS, then the three-dot menu in the top right > **Custom repositories**.
2. Add `https://github.com/jkaberg/hass-zte-kids` with the type **Integration**.
3. Search for `ZTE Kids` in HACS, open it and select **Download**.
4. Restart Home Assistant.
5. Go to **Settings > Devices & services > Add integration** and search for `ZTE Kids`.

</details>

### Option 2: Manual

1. Open your Home Assistant config directory.
2. Create `custom_components/` if needed.
3. Copy `custom_components/zte_kids/` from this repository into your Home Assistant config.
4. Restart Home Assistant.
5. Go to **Settings > Devices & services > Add integration** and search for `ZTE Kids`.

## Initial setup

Configuration is UI-only via the Home Assistant config flow.

> [!TIP]
> Use a dedicated ZTE Kids account for the integration. Logging in through Home Assistant will invalidate the session in the mobile app, so using a dedicated account helps avoid being logged out on your main account.

> [!IMPORTANT]
> If the upstream account requires an interactive captcha or verification challenge, setup shows an error and can't continue. The integration can detect that flow, but Home Assistant cannot complete it.

| Field | Required | Default | Description |
|---|---|---|---|
| Username | Yes | - | ZTE Kids account username or email. |
| Password | Yes | - | Account password used in the mobile app. |

> [!TIP]
> If authentication fails, verify the username and password first. If those are correct, retry from the app and check whether the account is being forced through a captcha challenge.

An expired session is renewed automatically with the stored password. If the
login itself is refused, Home Assistant asks for the password again. To change
it yourself, use **Reconfigure** on the integration.

## How data stays fresh

State is read by polling the ZTE Kids service over HTTPS. The polling interval
is set per watch, from 5 to 60 minutes, and defaults to 30. **Locate now** asks
the watch for a fresh position in between, and **Refresh data** re-reads the
account without waking the watch.

The vendor app also uses an MQTT broker for live updates. This integration does
not connect to it, because the broker has no TLS endpoint with a certificate
that can be verified.

> [!IMPORTANT]
> Versions before 0.6.0 had a "Real-time updates" option using that broker. It
> is removed, and so are the `zte_kids_message` and `zte_kids_safe_zone` events.
> Automations using them can trigger on the safe zone `binary_sensor` or the
> unread messages `sensor` instead, which update on each poll.

## Available entities

Each watch on the account becomes one Home Assistant device with around 27
entities, depending on what the watch reports it can do.

### Sensors

| Entity | Notes |
|---|---|
| `device_tracker` | GPS position, with address and accuracy as attributes. |
| `sensor` Battery | Percentage, as last reported by the watch. |
| `sensor` Steps | Step count from the device list. |
| `sensor` Distance today / Calories today | From the watch's daily activity totals. |
| `sensor` Unread messages | Unread count for this watch. |
| `sensor` Location updated | When the watch last reported a fix. Use this to tell a fresh position from a stale one. |
| `sensor` SOS numbers set | How many SOS numbers are stored on the watch. The numbers themselves are not exposed. |
| `sensor` Permissions enabled | How many of the watch's feature permissions are on, with each one as an attribute. |
| `binary_sensor` per safe zone | Whether the watch is inside a configured safe zone. |
| `update` Firmware | Installed and available firmware; installing tells the watch to start upgrading. |

Safe-zone occupancy is computed locally from the watch's position against the
zone's centre and radius, because the service only pushes enter/exit events.
That keeps it correct at any polling interval.

### Actions

| Entity | What it does |
|---|---|
| `button` Locate now | Asks the watch for a fresh fix, then re-checks a few times over ~45 seconds. |
| `button` Refresh data | Re-reads the account from the API without waking the watch. |
| `button` Find watch | Makes the watch ring. |
| `button` Restart watch | Reboots the watch. |
| `button` Power off watch | Powers the watch off. **Disabled by default** — see below. |
| `notify` Message | Sends a text message to the watch, up to 500 characters. |

Send a message from an automation with the standard notify action:

```yaml
action: notify.send_message
target:
  entity_id: notify.watch_1_message
data:
  message: "Home by six please"
```

> [!WARNING]
> **Power off** is disabled by default because a watch that has been powered
> off remotely can only be switched back on by hand — until someone reaches the
> child, there is no location tracking. Enable it from the device page if you
> want it. **Restart** is not disabled, because the watch comes back on its own.

> [!NOTE]
> A command succeeding means the ZTE service accepted it, not that the watch
> carried it out. The watch has to be online and connected for a command to
> take effect, exactly as in the mobile app.

Ring, restart and power off are rate limited to one every 5 seconds per watch
and are rejected rather than queued if pressed faster. Settings writes are not
rate limited, so a script can set several in a row.

### Settings

| Entity | Setting |
|---|---|
| `select` Location mode | Precision / Normal / Power saving. Precision costs the most battery. |
| `switch` Battery saver | Long-life mode. |
| `switch` Auto answer calls | |
| `switch` Call whitelist | Only accept calls from known contacts. |
| `switch` Receive SMS / SMS from family only | |
| `switch` Scheduled power off | Uses the window set by the service below. |
| `switch` Shutdown protection | Requires a code on the watch before it powers off. |
| `switch` Task reminder | |
| `number` Step goal | Daily step target. |
| `number` Polling interval, `switch` Polling enabled | How often this watch is polled, 5 to 60 minutes. See [How data stays fresh](#how-data-stays-fresh). |

The watch's feature permissions (location, battery, SMS, activity and apps) have
no switches. They gate whole subsystems on the watch and most people should
never touch them, so they are changed with `zte_kids.set_permissions` instead.

### Services

Some settings are transactional — the wire format carries the whole object, so
the SOS set is one write of three numbers and the power-off window is one write
of a switch and both ends. Splitting those across one entity per field would
turn a single change into several partial ones, so they are services instead:

| Service | Sets |
|---|---|
| `zte_kids.set_sos_numbers` | The three SOS numbers. |
| `zte_kids.set_power_off_schedule` | Scheduled power-off window. |
| `zte_kids.set_shutdown_protection` | Shutdown protection and its code. |
| `zte_kids.set_task_reminder` | Task reminder state and time. |
| `zte_kids.set_permissions` | The watch's feature permissions. |

```yaml
action: zte_kids.set_sos_numbers
data:
  device_id: "{{ device_id('device_tracker.watch_1') }}"
  number_1: "+4712345678"
  number_2: "+4787654321"
```

A field you leave out keeps its value: the integration reads it from the watch
right before writing. If it can't be read the action fails and nothing is
written.

## Debug logging

To inspect signed API requests, responses, and polling decisions, enable debug logging for the integration loggers in Home Assistant:

```yaml
logger:
  default: warning
  logs:
    custom_components.zte_kids.coordinator: debug
    custom_components.zte_kids.sdk.http: debug
```

What each logger shows:

- `custom_components.zte_kids.coordinator`: polling decisions, skipped snapshot updates, and force-refresh behavior.
- `custom_components.zte_kids.sdk.http`: outbound request method/path plus redacted query/body/header data, and redacted JSON responses.

Debug logs redact secrets and personal data: tokens, names, message text, SOS
numbers, the shutdown code, coordinates and addresses are replaced, and identifiers such as
the IMEI keep only their last four characters so lines stay correlatable.

For bug reports, prefer the integration's **Download diagnostics** button on
the config entry. It captures the same state with names, ids and addresses
redacted.
