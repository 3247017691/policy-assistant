"""ResidencyEventCycle (asyncio loop + Protect Threads).

Backgroundnacos-sdk-python 3.x And thebottom is... grpc.aio, Client (channel)Andwhere it wascreated.
Eventloopbound,then call fromothercycles andthrow
"RuntimeError: ... got Future ... attached to a different loop".

The caller of thisproject isdistributed inmultiplecycles
- FastAPI Maincycle (startup/shutdown, async Route)
- Backstagecycle of thismodule (SyncBusinessCodepass) run_coroutine_threadsafe Pie.)
- Test theself-builtcycle ofscripts (asyncio.run)

SolveAll nacos ClientOperationsUnifiedlysent to thispermanentloop forexecution (see
config/NacosConfig.py Its... _dispatch), The callerdoes not have tocare aboutwhichcycle he is in.
"""
import asyncio
import threading
from typing import Any, Coroutine, Optional


class LoopRunner:
    """Singleresidentcycleone daemon Thread + One. run_forever Thecycle ofevents."""

    _instance: Optional["LoopRunner"] = None
    _lock = threading.Lock()

    def __init__(self):
        self._loop = asyncio.new_event_loop()
        self._thread = threading.Thread(target=self._loop.run_forever,
                                        name="async-runner-loop", daemon=True)
        self._thread.start()

    @classmethod
    def instance(cls) -> "LoopRunner":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @property
    def loop(self) -> asyncio.AbstractEventLoop:
        return self._loop

    def run(self, coro: Coroutine[Any, Any, Any]) -> Any:
        """Implement thecoordinationprocess andblock thewaiting forresults in the back-officecycle (anythread can beadjusted)).

        ⚠️ Do not recycle yourownco-ordinated call in backstagepleasedirect thatscene. await.
        """
        return asyncio.run_coroutine_threadsafe(coro, self._loop).result()

    async def run_async(self, coro: Coroutine[Any, Any, Any]) -> Any:
        """Implement theprocess in the back-officecycle and await Outcome (for async Codecalls, noblocking callerloops).

        - Call thesquare andcircle backstage. → Direct await (Zero-turn.)
        - Caller inotherloops → run_coroutine_threadsafe Pie. + wrap_future Wait.
          Backstageloops arededicated topermanentloops,availableat any time, and will not belocked in anydirection.
        """
        if asyncio.get_running_loop() is self._loop:
            return await coro
        future = asyncio.run_coroutine_threadsafe(coro, self._loop)
        return await asyncio.wrap_future(future)
