#  app/realtime/encoder.py

import cv2


def encode_frame(frame):

    success, buffer = cv2.imencode(
        ".jpg",
        frame,
        [
            cv2.IMWRITE_JPEG_QUALITY,
            70,
        ],
    )

    if not success:
        return None

    return buffer.tobytes()
