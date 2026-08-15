"""内存版 StreamBridge —— 生产者/消费者解耦，支持 Last-Event-ID 回放。"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any, AsyncIterator

END_EVENT = "end"


@dataclass
class StreamEvent:
    id: int
    event: str
    data: Any


class StreamBridge:
    def __init__(self):
        self._events: dict[str, list[StreamEvent]] = {}
        self._subscribers: dict[str, list[asyncio.Queue]] = {}
        self._next_id = 0

    def publish(self, run_id: str, event: str, data: Any) -> None:
        evt = StreamEvent(id=self._next_id, event=event, data=data)
        self._next_id += 1
        self._events.setdefault(run_id, []).append(evt)
        for q in list(self._subscribers.get(run_id, [])):
            q.put_nowait(evt)

    def publish_end(self, run_id: str) -> None:
        self.publish(run_id, END_EVENT, None)

    async def subscribe(self, run_id: str, last_event_id: int | None = None) -> AsyncIterator[StreamEvent]:
        q: asyncio.Queue[StreamEvent] = asyncio.Queue()
        self._subscribers.setdefault(run_id, []).append(q)
        try:
            for evt in self._events.get(run_id, []):
                if last_event_id is None or evt.id > last_event_id:
                    yield evt
                    if evt.event == END_EVENT:
                        return
            while True:
                evt = await q.get()
                yield evt
                if evt.event == END_EVENT:
                    return
        finally:
            subs = self._subscribers.get(run_id, [])
            if q in subs:
                subs.remove(q)
