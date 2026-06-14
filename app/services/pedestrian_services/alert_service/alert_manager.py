from sqlalchemy.orm import Session

from app.database import db
from app.models.pedestrian_models.alert_model import Alert

from .cooldown_manager import (
    cooldown_manager,
)

from .frame_capture import (
    FrameCapture,
)


class AlertManager:

    def trigger_overcrowding_alert(
        self,
        db: Session,
        frame,
        job,
        person_count: int,
        cooldown_seconds: int = 30,
    ):

        if not cooldown_manager.can_trigger(
            job.id,
            cooldown_seconds,
        ):
            return

        frame_path = FrameCapture.save_frame(
            frame,
            job.id,
        )

        alert = Alert(
            job_id=job.id,
            person_count=person_count,
            threshold=job.threshold,
            message=(f"Overcrowding detected. " f"Count={person_count}"),
            frame_path=frame_path,
        )

        try:
            db.add(alert)
            db.commit()

        except Exception:
            db.rollback()
            raise


alert_manager = AlertManager()
