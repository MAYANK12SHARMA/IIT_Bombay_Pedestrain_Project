import cv2
import asyncio
import numpy as np

from app.services.pedestrian_services.streaming_services.stream_service import (
    stream_service,
)


async def generate_test_stream():

    stream_id = "test-stream"

    print("[TEST STREAM STARTED]")

    # =====================================
    # START DISPATCHER
    # =====================================

    stream_service.initialize_stream(stream_id)

    counter = 0

    while True:

        try:

            # =====================================
            # CREATE FRAME
            # =====================================

            frame = np.zeros(
                (720, 1280, 3),
                dtype=np.uint8,
            )

            # =====================================
            # DRAW TEST TEXT
            # =====================================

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

            # =====================================
            # SEND FRAME
            # =====================================

            stream_service.send_frame(
                stream_id,
                frame,
            )

            print(f"[FRAME SENT] {counter}")

            counter += 1

            await asyncio.sleep(0.03)

        except Exception as e:

            print(f"[GENERATOR ERROR] {e}")

            await asyncio.sleep(1)


if __name__ == "__main__":

    asyncio.run(generate_test_stream())
