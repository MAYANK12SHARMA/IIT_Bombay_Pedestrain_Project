import os

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException

from sqlalchemy.orm import Session

from app.database.db import get_db

from app.models.pedestrian_models.alert_model import Alert

from app.schemas.pedestrian_schemas.alert_schema import (
    AlertResponse,
)

router = APIRouter(
    prefix="/alerts",
    tags=["Alerts"],
)


# =====================================
# GET ALL ALERTS OF JOB
# =====================================


@router.get(
    "/job/{job_id}",
    response_model=list[AlertResponse],
)
def get_job_alerts(
    job_id: int,
    db: Session = Depends(get_db),
):

    alerts = (
        db.query(Alert)
        .filter(Alert.job_id == job_id)
        .order_by(Alert.created_at.desc())
        .all()
    )

    return alerts


# =====================================
# GET SINGLE ALERT OF JOB
# =====================================


@router.get(
    "/job/{job_id}/{alert_id}",
    response_model=AlertResponse,
)
def get_job_alert(
    job_id: int,
    alert_id: int,
    db: Session = Depends(get_db),
):

    alert = (
        db.query(Alert)
        .filter(
            Alert.job_id == job_id,
            Alert.id == alert_id,
        )
        .first()
    )

    if not alert:

        raise HTTPException(
            status_code=404,
            detail="Alert not found",
        )

    return alert


# =====================================
# DELETE SINGLE ALERT OF JOB
# =====================================


@router.delete(
    "/job/{job_id}/{alert_id}",
)
def delete_job_alert(
    job_id: int,
    alert_id: int,
    db: Session = Depends(get_db),
):

    alert = (
        db.query(Alert)
        .filter(
            Alert.job_id == job_id,
            Alert.id == alert_id,
        )
        .first()
    )

    if not alert:

        raise HTTPException(
            status_code=404,
            detail="Alert not found",
        )

    # Delete screenshot

    if alert.frame_path and os.path.exists(alert.frame_path):
        os.remove(alert.frame_path)

    db.delete(alert)

    db.commit()

    return {
        "message": "Alert deleted successfully",
        "job_id": job_id,
        "alert_id": alert_id,
    }


# =====================================
# DELETE ALL ALERTS OF JOB
# =====================================


@router.delete(
    "/job/{job_id}",
)
def delete_all_job_alerts(
    job_id: int,
    db: Session = Depends(get_db),
):

    alerts = db.query(Alert).filter(Alert.job_id == job_id).all()

    if not alerts:

        raise HTTPException(
            status_code=404,
            detail="No alerts found for job",
        )

    deleted_count = 0

    for alert in alerts:

        if alert.frame_path and os.path.exists(alert.frame_path):
            os.remove(alert.frame_path)

        db.delete(alert)

        deleted_count += 1

    db.commit()

    return {
        "message": "All alerts deleted successfully",
        "job_id": job_id,
        "deleted_alerts": deleted_count,
    }
     