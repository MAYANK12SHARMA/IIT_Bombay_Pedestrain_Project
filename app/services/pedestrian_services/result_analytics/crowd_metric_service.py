from sqlalchemy.orm import Session

from app.models.pedestrian_models.crowd_metric_model import (
    CrowdMetric,
)


class CrowdMetricService:

    def __init__(self):

        # =====================================
        # LAST SAVED SECOND
        # =====================================

        self.last_saved_second = {}

    # =====================================
    # SAVE METRIC
    # =====================================

    def save_metric(
        self,
        db: Session,
        job_id: int,
        frame_number: int,
        fps: float,
        crowd_count: int,
    ):

        # =====================================
        # FPS SAFETY
        # =====================================

        if fps <= 0:
            return

        # =====================================
        # CALCULATE TIMESTAMP
        # =====================================

        timestamp_seconds = (
            frame_number / fps
        )

        current_second = int(
            timestamp_seconds
        )

        # =====================================
        # INIT TRACKER
        # =====================================

        if (
            job_id
            not in self.last_saved_second
        ):
            self.last_saved_second[
                job_id
            ] = -1

        # =====================================
        # SAVE ONLY ONCE/SECOND
        # =====================================

        if (
            self.last_saved_second[
                job_id
            ]
            == current_second
        ):
            return

        # =====================================
        # UPDATE TRACKER
        # =====================================

        self.last_saved_second[
            job_id
        ] = current_second

        # =====================================
        # CREATE METRIC
        # =====================================

        metric = CrowdMetric(
            job_id=job_id,
            frame_number=frame_number,
            timestamp_seconds=timestamp_seconds,
            crowd_count=crowd_count,
        )

        db.add(metric)

        db.commit()