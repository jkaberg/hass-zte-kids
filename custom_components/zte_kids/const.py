from __future__ import annotations

from datetime import timedelta

from homeassistant.const import Platform

DOMAIN = "zte_kids"
CONF_DEVICE_POLLING = "device_polling"
CONF_POLLING_ENABLED = "enabled"
CONF_POLLING_INTERVAL = "interval_seconds"
PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.DEVICE_TRACKER,
    Platform.UPDATE,
    Platform.NOTIFY,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SWITCH,
    Platform.BUTTON,
]
DEFAULT_POLLING_INTERVAL = timedelta(minutes=30)
DEFAULT_POLLING_INTERVAL_SECONDS = 1800
DEVICE_POLLING_INTERVAL_MIN_SECONDS = 300
DEVICE_POLLING_INTERVAL_MAX_SECONDS = 3600
DEFAULT_DEVICE_POLLING_ENABLED = True

# Floor on how soon the next poll may be scheduled, so a deadline that is
# nearly due cannot turn into a burst of requests.
MIN_POLL_SCHEDULE_SECONDS = 30

# Minimum spacing between commands sent to the same watch. The upstream rate
# limits are undocumented, and these commands ring, reboot or power off a
# device a child is wearing, so repeats are rejected rather than queued.
COMMAND_COOLDOWN_SECONDS = 5.0

# After asking a watch for a position fix, re-poll on this schedule (seconds
# between polls) and stop as soon as the fix timestamp moves. The watch answers
# asynchronously, so a single immediate poll would read the previous fix.
LOCATE_POLL_DELAYS_SECONDS = (8, 12, 25)

# Upper bound on an outgoing message. The wire documents no limit, so this is
# ours: long enough for any real message, short enough to fail fast on a
# template that expanded into something enormous.
MAX_MESSAGE_LENGTH = 500

# Firmware versions and safe-zone definitions change rarely, so they are read
# on this slower cadence instead of on every poll.
SLOW_REFRESH_SECONDS = 6 * 60 * 60

# Default daily step goal offered when the watch has not reported one.
DEFAULT_STEP_GOAL = 8000
STEP_GOAL_MIN = 1000
STEP_GOAL_MAX = 50000
