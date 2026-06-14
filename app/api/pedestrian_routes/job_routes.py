import os
import json
import shutil
import uuid

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import UploadFile
from fastapi import File
from fastapi import Form
from fastapi import BackgroundTasks

from sqlalchemy.orm import Session

from app.database.db import get_db

from app.models.pedestrian_models.job_model import Job

from app.schemas.pedestrian_schemas.job_schema import (
    JobResponse,
    JobUpdate,
)

from app.services.pedestrian_services.streaming_services.runtime_state import (
    runtime_state_manager,
)

from app.workflow.pedestrian_core.video_processing.job_processor import (
    JobProcessor,
)

from app.workflow.pedestrian_core.live_streaming.realtime_stream_processor import (
    RealtimeStreamProcessor,
)

router = APIRouter()

# =====================================
# PROCESSORS
# =====================================

# Batch video processor
job_processor = JobProcessor()

# Realtime stream processor
realtime_processor = RealtimeStreamProcessor()

# =====================================
# CREATE JOB
# =====================================


@router.post(
    "/create",
    response_model=JobResponse,
)
async def create_job(
    # =====================================
    # FORM FIELDS
    # =====================================
    name: str = Form(...),
    source_type: str = Form(...),
    # RTSP URL or webcam source
    source: str = Form(None),
    threshold: int = Form(5),
    roi: str = Form(None),
    # =====================================
    # FILE UPLOAD
    # =====================================
    file: UploadFile = File(None),
    db: Session = Depends(get_db),
):
    """
    Create job ONLY.

    DOES NOT start processing.

    Processing will start later
    after frontend websocket connects.
    """

    # =====================================
    # PARSE ROI
    # =====================================

    parsed_roi = None

    if roi:

        try:

            parsed_roi = json.loads(roi)
            print("\n========== ROI RECEIVED ==========")
            print("Raw ROI String:")
            print(roi)

            print("\nParsed ROI:")
            print(parsed_roi)

            print("\nROI Type:")
            print(type(parsed_roi))

            if parsed_roi and parsed_roi.get("points"):
                print("\nFirst ROI Element:")
                print(parsed_roi["points"][0])
                print(type(parsed_roi["points"][0]))

            print("==================================\n")

        except Exception:

            raise HTTPException(
                status_code=400,
                detail="Invalid ROI JSON",
            )

    # =====================================
    # VIDEO JOB
    # =====================================

    if source_type == "video":

        if not file:

            raise HTTPException(
                status_code=400,
                detail="Video file required",
            )

        # Create upload directory
        os.makedirs(
            "uploads/videos",
            exist_ok=True,
        )

        # File extension
        ext = os.path.splitext(file.filename)[1]

        # Unique filename
        unique_name = f"{uuid.uuid4()}{ext}"

        # Full path
        file_path = os.path.join(
            "uploads/videos",
            unique_name,
        )

        # Save uploaded video
        with open(
            file_path,
            "wb",
        ) as buffer:

            shutil.copyfileobj(
                file.file,
                buffer,
            )

        source = file_path

    # =====================================
    # RTSP STREAM JOB
    # =====================================

    elif source_type == "rtsp":

        if not source:

            raise HTTPException(
                status_code=400,
                detail="RTSP source required",
            )

    # =====================================
    # WEBCAM JOB
    # =====================================

    elif source_type == "webcam":

        # Local webcam
        source = "0"

    # =====================================
    # INVALID SOURCE TYPE
    # =====================================

    else:

        raise HTTPException(
            status_code=400,
            detail="Invalid source type",
        )

    # =====================================
    # CREATE JOB
    # =====================================

    new_job = Job(
        name=name,
        source=source,
        source_type=source_type,
        threshold=threshold,
        roi=parsed_roi,
        status="created",
    )

    print("\n========== SAVING JOB ==========")
    print(f"Name: {name}")
    print(f"Source Type: {source_type}")
    print(f"Threshold: {threshold}")
    print(f"ROI Being Saved: {parsed_roi}")
    print("================================\n")

    # Save to DB
    db.add(new_job)

    db.commit()

    db.refresh(new_job)

    print("\n========== JOB SAVED ==========")
    print(f"Job ID: {new_job.id}")
    print(f"ROI in DB Object: {new_job.roi}")
    print(f"ROI Type: {type(new_job.roi)}")
    print("================================\n")

    print(f"[JOB CREATED] {new_job.id}")

    return new_job


# =====================================
# START JOB PROCESSING
# =====================================


@router.post("/{job_id}/start")
async def start_job(
    job_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Start processing ONLY after
    frontend websocket connects.
    """

    # =====================================
    # FIND JOB
    # =====================================

    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:

        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    # =====================================
    # PREVENT DUPLICATE START
    # =====================================

    if job.status not in [
        "created",
        "waiting_for_client",
    ]:

        raise HTTPException(
            status_code=400,
            detail=(f"Job already " f"{job.status}"),
        )

    print(f"[STARTING JOB] {job.id}")

    # =====================================
    # UPDATE STATUS
    # =====================================

    job.status = "starting"

    db.commit()

    # =====================================
    # VIDEO PROCESSING
    # =====================================

    if job.source_type == "video":

        background_tasks.add_task(
            job_processor.process_job,
            job.id,
        )

    # =====================================
    # RTSP / WEBCAM
    # =====================================

    elif job.source_type in [
        "rtsp",
        "webcam",
    ]:

        background_tasks.add_task(
            realtime_processor.process_stream,
            job.id,
        )

    return {
        "message": "Job started",
        "job_id": job.id,
    }


# =====================================
# GET ALL JOBS
# =====================================


@router.get(
    "/",
    response_model=list[JobResponse],
)
def get_jobs(
    db: Session = Depends(get_db),
):

    jobs = db.query(Job).all()

    return jobs


# =====================================
# GET SINGLE JOB
# =====================================


@router.get(
    "/{job_id}",
    response_model=JobResponse,
)
def get_job(
    job_id: int,
    db: Session = Depends(get_db),
):

    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:

        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    return job


# =====================================
# UPDATE JOB
# =====================================


@router.put(
    "/{job_id}",
    response_model=JobResponse,
)
def update_job(
    job_id: int,
    job_update: JobUpdate,
    db: Session = Depends(get_db),
):

    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:

        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    # =====================================
    # UPDATE NAME
    # =====================================

    if job_update.name is not None:

        job.name = job_update.name

    # =====================================
    # UPDATE THRESHOLD
    # =====================================

    if job_update.threshold is not None:

        job.threshold = job_update.threshold

    # =====================================
    # UPDATE ROI
    # =====================================

    if job_update.roi is not None:

        job.roi = job_update.roi

    # =====================================
    # UPDATE ACTIVE STATE
    # =====================================

    if job_update.is_active is not None:

        job.is_active = job_update.is_active

    db.commit()

    db.refresh(job)

    return job


# =====================================
# DELETE JOB
# =====================================


@router.delete("/{job_id}")
def delete_job(
    job_id: int,
    db: Session = Depends(get_db),
):

    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:

        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    # =====================================
    # DELETE INPUT VIDEO
    # =====================================

    if job.source_type == "video" and os.path.exists(job.source):

        os.remove(job.source)

    # =====================================
    # DELETE OUTPUT VIDEO
    # =====================================

    if job.output_video_path and os.path.exists(job.output_video_path):

        os.remove(job.output_video_path)

    # =====================================
    # DELETE DB RECORD
    # =====================================

    db.delete(job)

    db.commit()

    return {"message": "Job deleted successfully"}


# =====================================
#  STOP JOB
# =====================================


@router.post("/{job_id}/stop")
async def stop_job(
    job_id: int,
    db: Session = Depends(get_db),
):
    """
    Stop active processing job.
    """

    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:

        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    job.is_active = False

    job.status = "stopped"

    db.commit()

    print(f"[JOB STOPPED] {job.id}")

    return {
        "message": "Job stopped",
        "job_id": job.id,
    }


# =====================================
# GET RUNTIME STATE
# ====================================


@router.get("/{job_id}/runtime")
async def get_runtime_state(
    job_id: int,
):
    """
    Live runtime metrics
    from memory.
    """

    runtime = runtime_state_manager.get_job(str(job_id))

    return runtime
