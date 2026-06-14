# import cv2

# from fastapi import WebSocket

# from collections import defaultdict


# class StreamManager:

#     def __init__(self):
#         """
#         Enterprise realtime stream manager.

#         Responsibilities:
#         - manage WebSocket clients
#         - broadcast frames
#         - multi-camera support
#         """

#         # =====================================
#         # ACTIVE CONNECTIONS
#         # =====================================

#         self.active_connections = defaultdict(list)

#     # =====================================
#     # CONNECT CLIENT
#     # =====================================

#     async def connect(self, websocket: WebSocket, stream_id: str):

#         await websocket.accept()

#         self.active_connections[stream_id].append(websocket)


#         print(f"[WS CONNECTED] " f"Stream={stream_id}")

#     # =====================================
#     # DISCONNECT CLIENT
#     # =====================================

#     def disconnect(self, websocket: WebSocket, stream_id: str):

#         if websocket in self.active_connections[stream_id]:

#             self.active_connections[stream_id].remove(websocket)

#         print(f"[WS DISCONNECTED] " f"Stream={stream_id}")

#     # =====================================
#     # BROADCAST FRAME
#     # =====================================

#     async def broadcast_frame(self, stream_id: str, frame):
#         """
#         Send frame to all viewers.
#         """

#         if stream_id not in self.active_connections:

#             return

#         connections = self.active_connections[stream_id]


#         success, buffer = cv2.imencode(".jpg", frame)

#         if not success:

#             print("[FRAME ENCODE FAILED]")

#             return

#         frame_bytes = buffer.tobytes()

#         disconnected = []

#         # =====================================
#         # SEND FRAME
#         # =====================================

#         for websocket in connections:

#             try:

#                 await websocket.send_bytes(frame_bytes)


#                 print(f"[FRAME SENT] " f"Stream={stream_id}")

#             except Exception as e:

#                 print(f"[WS SEND FAILED] " f"{e}")

#                 disconnected.append(websocket)

#         # =====================================
#         # CLEANUP
#         # =====================================

#         for ws in disconnected:

#             self.disconnect(ws, stream_id)


# # =====================================
# # GLOBAL SINGLETON
# # =====================================

# stream_manager = StreamManager()
