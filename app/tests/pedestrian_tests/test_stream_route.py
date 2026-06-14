import asyncio
import cv2
import numpy as np

from fastapi import APIRouter

from app.services.pedestrian_services.streaming_services.stream_service import (
    stream_service,
)

router = APIRouter()


@router.get("/start-test-stream")
async def start_test_stream():

    stream_id = "test-stream"

    async def generate_frames():

        print("[TEST STREAM STARTED]")

        stream_service.initialize_stream(stream_id)

        counter = 0

        while True:

            try:

                frame = np.zeros(
                    (720, 1280, 3),
                    dtype=np.uint8,
                )

                cv2.putText(
                    frame,
                    f"Frame: {counter}",
                    (100, 100),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    2,
                    (0, 255, 0),
                    4,
                )

                cv2.putText(
                    frame,
                    "Realtime Stream Working",
                    (100, 200),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    2,
                    (255, 255, 255),
                    4,
                )

                stream_service.send_frame(
                    stream_id,
                    frame,
                )

                print(f"[FRAME SENT] {counter}")

                counter += 1

                await asyncio.sleep(0.03)

            except Exception as e:

                print(f"[TEST STREAM ERROR] {e}")

                await asyncio.sleep(1)

    asyncio.create_task(generate_frames())

    return {"status": "started"}
