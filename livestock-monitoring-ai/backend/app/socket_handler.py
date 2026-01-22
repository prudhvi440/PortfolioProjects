from __future__ import annotations

from dataclasses import dataclass

import socketio


@dataclass
class MqttPublisher:
    client: object

    def publish(self, topic: str, payload: str) -> None:
        self.client.publish(topic, payload)


def create_socket_server(publisher: MqttPublisher) -> socketio.AsyncServer:
    sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins="*")

    @sio.event
    async def emergency_stop(sid, data):
        _ = (sid, data)
        publisher.publish("farm/machinery/command", "shutdown_all")
        await sio.emit("emergency_stop_ack", {"status": "broadcast"})

    return sio
