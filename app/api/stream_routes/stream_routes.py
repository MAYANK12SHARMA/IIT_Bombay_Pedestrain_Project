# from fastapi import APIRouter
# from fastapi import WebSocket
# from fastapi import WebSocketDisconnect

# from app.core.stream_manager import stream_manager

# router = APIRouter(prefix="/streams")


# # =====================================
# # REALTIME STREAM ENDPOINT
# # =====================================


# @router.websocket("/{stream_id}/")
# async def websocket_stream(websocket: WebSocket, stream_id: str):

#     await stream_manager.connect(websocket, stream_id)

#     try:

#         while True:

#             # Keep connection alive
#             await websocket.receive_text()

#     except WebSocketDisconnect:

#         stream_manager.disconnect(websocket, stream_id)
