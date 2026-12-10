"""Kill the process when the scan loop stops making progress.

The restart loop (RUN_LOOP.bat or any supervisor) only sees a process that
exits. A scan stuck forever (a hung connection, a deadlock) looks alive to it:
on 6 December 2026 the bot sat frozen for three days. A plain thread, outside
the event loop, checks that cycles keep finishing and exits hard otherwise.
"""

from __future__ import annotations

import logging
import os
import threading
import time

log = logging.getLogger("watchdog")

EXIT_CODE = 75


class Watchdog:
    def __init__(self, timeout: float, check_every: float = 60.0, exit=os._exit):
        self.timeout = timeout
        self.check_every = check_every
        self._exit = exit
        self._last = time.monotonic()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="watchdog", daemon=True)

    def beat(self) -> None:
        """Call whenever the scan loop makes progress."""
        self._last = time.monotonic()

    def start(self) -> Watchdog:
        self._thread.start()
        return self

    def stop(self) -> None:
        self._stop.set()

    def stalled_for(self) -> float:
        return time.monotonic() - self._last

    def _run(self) -> None:
        while not self._stop.wait(self.check_every):
            stalled = self.stalled_for()
            if stalled > self.timeout:
                log.error("No scan finished for %.0f s: exiting so the restart loop starts a "
                          "fresh process", stalled)
                logging.shutdown()
                self._exit(EXIT_CODE)
                return
