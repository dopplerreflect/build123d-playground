"""Desktop notifications through the ``notify-send`` command (libnotify).

The module is deliberately dependency-free: it shells out to ``notify-send``,
which the dev shell provides via ``pkgs.libnotify``.
"""

import subprocess
from typing import Literal

__all__ = ["notify_send"]

Urgency = Literal["low", "normal", "critical"]


def notify_send(
    text: str,
    *,
    title: str = "build123d",
    urgency: Urgency | None = None,
    timeout_ms: int | None = None,
    replace_id: int | None = None,
) -> bool:
    """Show a desktop notification whose body is ``text``.

    The command is run without a shell, so ``text`` is passed through as a
    single argument and needs no quoting or escaping.  ``replace_id`` reuses an
    existing notification instead of stacking a new one, and ``timeout_ms``
    overrides how long the notification stays on screen.

    Returns ``True`` when ``notify-send`` reports success, and ``False`` when it
    is not installed or the notification could not be delivered, so callers
    such as error handlers never fail because of a notification.
    """
    command = ["notify-send"]
    if urgency is not None:
        command += ["-u", urgency]
    if timeout_ms is not None:
        command += ["-t", str(timeout_ms)]
    if replace_id is not None:
        command += ["-r", str(replace_id)]
    command += [title, text]

    try:
        result = subprocess.run(command, check=False, capture_output=True)
    except OSError:
        return False
    return result.returncode == 0
