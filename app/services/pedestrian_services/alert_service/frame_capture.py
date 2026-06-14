import os
import cv2
import uuid


class FrameCapture:

    @staticmethod
    def save_frame(
        frame,
        job_id: int,
    ):

        os.makedirs(
            f"outputs/alerts/job_{job_id}",
            exist_ok=True,
        )

        filename = f"{job_id}_{uuid.uuid4().hex}.jpg"

        path = os.path.join(
            f"outputs/alerts/job_{job_id}",
            filename,
        )

        cv2.imwrite(
            path,
            frame,
        )

        return path
