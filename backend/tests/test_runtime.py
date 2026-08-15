"""运行时（StreamBridge / RunManager）测试。"""

from __future__ import annotations

from teymer.runtime import RunManager, StreamBridge


async def test_stream_bridge_publish_subscribe():
    bridge = StreamBridge()
    bridge.publish("r1", "values", {"a": 1})
    bridge.publish_end("r1")
    events = [e async for e in bridge.subscribe("r1")]
    assert [e.event for e in events] == ["values", "end"]
    assert events[0].data == {"a": 1}


async def test_stream_bridge_replay():
    bridge = StreamBridge()
    bridge.publish("r1", "values", {"seq": 1})
    bridge.publish("r1", "values", {"seq": 2})
    bridge.publish_end("r1")
    events = [e async for e in bridge.subscribe("r1", last_event_id=0)]
    # 跳过 id==0 的事件
    assert [e.data for e in events if e.event == "values"] == [{"seq": 2}]


def test_run_manager():
    rm = RunManager()
    rec = rm.create("r1", "t1")
    assert rec.status == "pending"
    rm.set_status("r1", "running")
    assert rm.get("r1").status == "running"
    rm.set_status("r1", "success")
    assert rm.get("r1").status == "success"
