import os
from anyio import current_time
import cv2
import time

from sqlalchemy.orm import Session

from app.models.pedestrian_models.alert_model import Alert


class AlertEngine:

    def __init__(self):

        self.last_alert_time = 0

    def trigger_alert(
        self,
        db: Session,
        frame,
        person_count: int,
        job,
        alert_type: str = "overcrowding",
        cooldown: int = 10,
    ):

        # =====================================
        # ALERT COOLDOWN
        # =====================================

        current_time = time.time()

        if current_time - self.last_alert_time < cooldown:

            return None

        # =====================================
        # CREATE ALERT IMAGE
        # =====================================
        
        alert_dir = os.path.join(
            "outputs",
            "alerts",
            f"job_{job.id}",
        )

        os.makedirs(
            alert_dir,
            exist_ok=True,
        )

        filename = os.path.join(
            alert_dir,
            f"alert_{int(current_time)}.jpg",
        )

        # os.makedirs("outputs/alerts", exist_ok=True)

        # filename = f"outputs/alerts/" f"alert_{job.id}_{int(current_time)}.jpg"

        cv2.imwrite(filename, frame)

        # =====================================
        # CREATE MESSAGE
        # =====================================

        message = f"Threshold exceeded. " f"Detected {person_count} persons."

        # =====================================
        # CREATE ALERT
        # =====================================

        new_alert = Alert(
            # FOREIGN KEY
            job_id=job.id,
            crowd_count=person_count,
            threshold=job.threshold,
            message=message,
            frame_path=filename,
            is_resolved=False,
        )

        # Save to database
        db.add(new_alert)

        db.commit()

        db.refresh(new_alert)

        # Update cooldown timer
        self.last_alert_time = current_time

        print(f"[ALERT CREATED] " f"Job={job.name} " f"Persons={person_count}")

        return new_alert
