"""The daily question limit of the public app, shared by all visitors.

Why: every real answer costs money, and the limit per session starts again when a visitor
reloads the page. This one does not. It lives in the app's memory, so a restart of the app
sets it back to zero. That is why the monthly spending limit in the Anthropic Console is
the real safety net, and this one only keeps normal use small.
"""

from __future__ import annotations

import threading
from datetime import date, datetime, timezone


def _today() -> date:
    return datetime.now(timezone.utc).date()


class DailyLimit:
    """Counts questions per day (UTC). Safe when several visitors ask at the same time."""

    def __init__(self, per_day: int) -> None:
        self.per_day = per_day
        self._day, self._used = _today(), 0
        self._lock = threading.Lock()

    def _new_day(self) -> None:
        if self._day != _today():
            self._day, self._used = _today(), 0

    def left(self) -> int:
        with self._lock:
            self._new_day()
            return self.per_day - self._used

    def take(self) -> bool:
        """Use up one question; False when none is left.

        Called before the model is asked, not after: otherwise many visitors asking at the
        same moment could all pass the check. A failed answer counts too, as it may have
        cost money.
        """
        with self._lock:
            self._new_day()
            if self._used >= self.per_day:
                return False
            self._used += 1
            return True
