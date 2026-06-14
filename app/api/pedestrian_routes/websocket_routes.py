# app/realtime/websocket_routes.py
from fastapi import (
    APIRouter,
    WebSocket,
    WebSocketDisconnect,
)

from app.services.pedestrian_services.streaming_services.connection_manager import (
    connection_manager,
)

router = APIRouter(
    prefix="/streams",
    tags=["Realtime Streams"],
)


@router.get("/health")
async def health():

    return {"status": "ok"}


@router.websocket("/{stream_id}")
async def websocket_stream(
    websocket: WebSocket,
    stream_id: str,
):

    print(f"[WS CONNECTION REQUEST] {stream_id}")

    await connection_manager.connect(
        websocket,
        stream_id,
    )

    print(f"[WS CONNECTED] {stream_id}")

    try:

        while True:

            data = await websocket.receive_text()

            print(f"[WS MESSAGE] {data}")

    except WebSocketDisconnect:

        print(f"[WS DISCONNECTED] {stream_id}")

        connection_manager.disconnect(
            websocket,
            stream_id,
        )

    except Exception as e:

        print(f"[WS ERROR] {e}")

        connection_manager.disconnect(
            websocket,
            stream_id,
        )
