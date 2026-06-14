# # app/realtime/connection_manager.py


# from collections import defaultdict

# from fastapi import WebSocket


# class ConnectionManager:

#     def __init__(self):

#         self.active_connections = defaultdict(list)

#     async def connect(
#         self,
#         websocket: WebSocket,
#         stream_id: str,
#     ):

#         await websocket.accept()

#         self.active_connections[stream_id].append(
#             websocket,
#         )

#         print(
#             f"[WS CONNECTED] stream={stream_id}",
#         )

#     def disconnect(
#         self,
#         websocket: WebSocket,
#         stream_id: str,
#     ):

#         if stream_id not in self.active_connections:
#             return

#         if websocket in self.active_connections[stream_id]:

#             self.active_connections[stream_id].remove(
#                 websocket,
#             )

#         if len(self.active_connections[stream_id]) == 0:

#             del self.active_connections[stream_id]

#         print(
#             f"[WS DISCONNECTED] stream={stream_id}",
#         )

#     async def broadcast(
#         self,
#         stream_id: str,
#         frame: bytes,
#     ):

#         if stream_id not in self.active_connections:
#             return

#         dead_connections = []

#         for websocket in self.active_connections[stream_id]:

#             try:

#                 await websocket.send_bytes(frame)

#             except Exception as e:

#                 print(f"[WS SEND ERROR] {e}")

#                 dead_connections.append(websocket)

#         for websocket in dead_connections:

#             self.disconnect(
#                 websocket,
#                 stream_id,
#             )


# connection_manager = ConnectionManager()

from collections import defaultdict

from fastapi import WebSocket


class ConnectionManager:

    def __init__(self):

        # =====================================
        # ACTIVE CONNECTIONS
        # =====================================

        self.active_connections = defaultdict(list)

        # =====================================
        # CLIENT TRACKING
        # =====================================

        self.client_counts = defaultdict(int)

    async def connect(
        self,
        websocket: WebSocket,
        stream_id: str,
    ):

        await websocket.accept()

        self.active_connections[stream_id].append(websocket)

        self.client_counts[stream_id] += 1

        print(
            f"[WS CONNECTED] "
            f"stream={stream_id} | "
            f"clients={self.client_counts[stream_id]}"
        )

    def disconnect(
        self,
        websocket: WebSocket,
        stream_id: str,
    ):

        if stream_id not in self.active_connections:
            return

        if websocket in self.active_connections[stream_id]:

            self.active_connections[stream_id].remove(websocket)

        self.client_counts[stream_id] -= 1

        if self.client_counts[stream_id] <= 0:

            del self.client_counts[stream_id]

        if len(self.active_connections[stream_id]) == 0:

            del self.active_connections[stream_id]

        print(f"[WS DISCONNECTED] " f"stream={stream_id}")

    async def broadcast(
        self,
        stream_id: str,
        frame: bytes,
    ):

        if stream_id not in self.active_connections:
            return

        dead_connections = []

        for websocket in self.active_connections[stream_id]:

            try:

                await websocket.send_bytes(frame)

            except Exception as e:

                print(f"[WS SEND ERROR] {e}")

                dead_connections.append(websocket)

        for websocket in dead_connections:

            self.disconnect(
                websocket,
                stream_id,
            )

    def has_clients(
        self,
        stream_id: str,
    ) -> bool:

        return (
            self.client_counts.get(
                stream_id,
                0,
            )
            > 0
        )


connection_manager = ConnectionManager()
