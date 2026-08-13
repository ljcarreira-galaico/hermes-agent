from __future__ import annotations

import asyncio
from types import SimpleNamespace

from agent import relay_runtime


class _Subscribers:
    def __init__(self) -> None:
        self.sync_calls = 0
        self.async_calls = 0

    def flush(self) -> None:
        self.sync_calls += 1
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return
        raise RuntimeError("sync flush called inside running event loop")

    async def flush_async(self) -> None:
        self.async_calls += 1


class _Scope:
    def __init__(self) -> None:
        self.handle = object()

    def push(self, *args, **kwargs):
        return self.handle

    def pop(self, *args, **kwargs) -> None:
        return None


class _Relay:
    ScopeType = SimpleNamespace(Agent=object())

    def __init__(self) -> None:
        self.scope = _Scope()
        self.subscribers = _Subscribers()

    @staticmethod
    def get_scope_stack() -> None:
        return None


def test_close_session_uses_sync_flush_without_running_loop() -> None:
    relay = _Relay()
    runtime = relay_runtime.RelayRuntime(relay=relay, profile_key="test")
    runtime.ensure_session({"session_id": "session-1"})

    runtime.close_session({"session_id": "session-1"})

    assert relay.subscribers.sync_calls == 1
    assert relay.subscribers.async_calls == 0
    assert runtime.get_session("session-1") is None
    runtime.shutdown()


def test_close_session_uses_async_flush_inside_running_loop() -> None:
    async def run() -> None:
        relay = _Relay()
        runtime = relay_runtime.RelayRuntime(relay=relay, profile_key="test")
        runtime.ensure_session({"session_id": "session-1"})

        runtime.close_session({"session_id": "session-1"})
        await asyncio.sleep(0)

        assert relay.subscribers.sync_calls == 0
        assert relay.subscribers.async_calls == 1
        assert runtime.get_session("session-1") is None
        runtime.shutdown()

    asyncio.run(run())
