import os
import mimetypes

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException

from fastapi.responses import FileResponse

from sqlalchemy.orm import Session

from app.database.db import get_db

from app.models.pedestrian_models.job_model import Job

from app.models.pedestrian_models.alert_model import Alert

from app.models.pedestrian_models.crowd_metric_model import CrowdMetric

router = APIRouter()


# =====================================
# RESULTS METADATA
# =====================================

BACKEND_HOST = os.getenv("BACKEND_HOST", "127.0.0.1")
BACKEND_PORT = os.getenv("BACKEND_PORT", "8000")
BackendURL = f"http://{BACKEND_HOST}:{BACKEND_PORT}"


@router.get("/{job_id}/results")
async def get_job_results(
    job_id: int,
    db: Session = Depends(get_db),
):

    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:

        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    alerts = db.query(Alert).filter(Alert.job_id == job.id).all()

    return {
        "job_id": job.id,
        "job_name": job.name,
        "status": job.status,
        "source_type": job.source_type,
        "threshold": job.threshold,
        "processed_video": (
            f"{BackendURL}/results/{job.id}/video" if job.output_video_path else None
        ),
        "total_alerts": len(alerts),
        "created_at": job.created_at,
        "updated_at": job.updated_at,
    }


# =====================================
# VIDEO STREAM
# =====================================


@router.get("/{job_id}/video")
async def stream_processed_video(
    job_id: int,
    db: Session = Depends(get_db),
):

    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:

        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    if not job.output_video_path or not os.path.exists(job.output_video_path):

        raise HTTPException(
            status_code=404,
            detail="Processed video not found",
        )

    media_type = mimetypes.guess_type(job.output_video_path)[0] or "video/mp4"

    return FileResponse(
        path=job.output_video_path,
        media_type=media_type,
        filename=os.path.basename(job.output_video_path),
    )


# =====================================
# ALERTS
# =====================================


@router.get("/{job_id}/alerts")
async def get_job_alerts(
    job_id: int,
    db: Session = Depends(get_db),
):

    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:

        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    alerts = (
        db.query(Alert)
        .filter(Alert.job_id == job.id)
        .order_by(Alert.created_at.desc())
        .all()
    )

    response = []

    for alert in alerts:

        response.append(
            {
                "id": alert.id,
                "message": alert.message,
                "person_count": alert.person_count,
                "threshold": alert.threshold,
                "frame_path": f"{BackendURL}/{alert.frame_path.replace('\\', '/')}",
                "created_at": alert.created_at,
            }
        )

    return response


# =====================================
#  results analytics (crowd metrics)
# ====================================


@router.get("/{job_id}/analytics/")
async def get_crowd_metrics(
    job_id: int,
    db: Session = Depends(get_db),
):

    # =====================================
    # GET JOB
    # =====================================

    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:

        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    # =====================================
    # GET CROWD METRICS
    # =====================================

    crowd_metrics = (
        db.query(CrowdMetric)
        .filter(CrowdMetric.job_id == job.id)
        .order_by(CrowdMetric.timestamp_seconds.asc())
        .all()
    )

    # =====================================
    # TIMELINE RESPONSE
    # =====================================

    timeline = []

    for metric in crowd_metrics:

        timeline.append(
            {
                "id": metric.id,
                "frame_number": metric.frame_number,
                "timestamp_seconds": metric.timestamp_seconds,
                "crowd_count": metric.crowd_count,
                "created_at": metric.created_at,
            }
        )

    # =====================================
    # ANALYTICS CALCULATIONS
    # =====================================

    max_crowd = max(
        [metric.crowd_count for metric in crowd_metrics],
        default=0,
    )

    average_crowd = (
        sum([metric.crowd_count for metric in crowd_metrics]) / len(crowd_metrics)
        if crowd_metrics
        else 0
    )

    total_alerts = db.query(Alert).filter(Alert.job_id == job.id).count()

    # =====================================
    # RESPONSE
    # =====================================

    return {
        "job_id": job.id,
        "job_name": job.name,
        "status": job.status,
        "threshold": job.threshold,
        "source_type": job.source_type,
        "timeline": timeline,
        "max_crowd": max_crowd,
        "average_crowd": round(
            average_crowd,
            2,
        ),
        "total_alerts": total_alerts,
        "processed_video": (
            f"{BackendURL}/results/{job.id}/video" if job.output_video_path else None
        ),
        "created_at": job.created_at,
        "updated_at": job.updated_at,
    }
