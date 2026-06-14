from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException

from sqlalchemy.orm import Session

from app.database.db import get_db

from app.models.pedestrian_models import alert_model as Alert

from app.schemas.pedestrian_schemas.alert_schema import AlertCreate, AlertResponse

router = APIRouter()


# CREATE ALERT
@router.post("/", response_model=AlertResponse)
def create_alert(alert: AlertCreate, db: Session = Depends(get_db)):

    # Create DB object
    new_alert = Alert(
        job_id=alert.job_id,
        alert_type=alert.alert_type,
        message=alert.message,
        camera_name=alert.camera_name,
        person_count=alert.person_count,
        screenshot_path=alert.screenshot_path,
    )

    # Add to DB
    db.add(new_alert)

    # Save changes
    db.commit()

    # Refresh object
    db.refresh(new_alert)

    return new_alert


# GET ALL ALERTS
@router.get("/", response_model=list[AlertResponse])
def get_alerts(db: Session = Depends(get_db)):

    alerts = db.query(Alert).all()

    return alerts


# =====================================
# GET ALERTS OF PARTICULAR JOB
# =====================================


@router.get("/job/{job_id}", response_model=list[AlertResponse])
def get_job_alerts(job_id: int, db: Session = Depends(get_db)):

    alerts = db.query(Alert).filter(Alert.job_id == job_id).all()

    return alerts


# GET SINGLE ALERT
@router.get("/{alert_id}", response_model=AlertResponse)
def get_alert(alert_id: int, db: Session = Depends(get_db)):

    alert = db.query(Alert).filter(Alert.id == alert_id).first()

    if not alert:

        raise HTTPException(status_code=404, detail="Alert not found")

    return alert


# DELETE ALERT
@router.delete("/{alert_id}")
def delete_alert(alert_id: int, db: Session = Depends(get_db)):

    alert = db.query(Alert).filter(Alert.id == alert_id).first()

    if not alert:

        raise HTTPException(status_code=404, detail="Alert not found")

    db.delete(alert)

    db.commit()

    return {"message": "Alert deleted successfully"}
