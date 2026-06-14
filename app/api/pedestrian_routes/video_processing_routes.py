import os
import json
import shutil
import uuid

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
)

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

router = APIRouter(
    prefix="/video/jobs",
    tags=["Video Processing"],
)

# =====================================
# PROCESSOR
# =====================================

job_processor = JobProcessor()

# =====================================
# CREATE VIDEO JOB
# =====================================


@router.post(
    "/create",
    response_model=JobResponse,
)
async def create_video_job(
    name: str = Form(...),
    threshold: int = Form(5),
    roi: str = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):

    parsed_roi = None

    if roi:

        try:

            parsed_roi = json.loads(roi)

        except Exception:

            raise HTTPException(
                status_code=400,
                detail="Invalid ROI JSON",
            )

    # =====================================
    # SAVE VIDEO
    # =====================================

    os.makedirs(
        "uploads/videos",
        exist_ok=True,
    )

    ext = os.path.splitext(file.filename)[1]

    unique_name = f"{uuid.uuid4()}{ext}"

    file_path = os.path.join(
        "uploads/videos",
        unique_name,
    )

    with open(file_path, "wb") as buffer:

        shutil.copyfileobj(
            file.file,
            buffer,
        )

    # =====================================
    # CREATE JOB
    # =====================================

    new_job = Job(
        name=name,
        source=file_path,
        source_type="video",
        threshold=threshold,
        roi=parsed_roi,
        status="queued",
    )

    db.add(new_job)

    db.commit()

    db.refresh(new_job)

    return new_job


# =====================================
# START VIDEO JOB
# =====================================


@router.post("/{job_id}/start")
async def start_video_job(
    job_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):

    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:

        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    if job.source_type != "video":

        raise HTTPException(
            status_code=400,
            detail="Not a video job",
        )

    if job.status not in [
        "queued",
    ]:

        raise HTTPException(
            status_code=400,
            detail=f"Job already {job.status}",
        )

    background_tasks.add_task(
        job_processor.process_job,
        job.id,
    )

    return {
        "message": "Video processing started",
        "job_id": job.id,
    }


# =====================================
# STOP VIDEO JOB
# =====================================


@router.post("/{job_id}/stop")
async def stop_video_job(
    job_id: int,
    db: Session = Depends(get_db),
):

    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:

        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    job.is_active = False

    db.commit()

    return {
        "message": "Video processing stopped",
        "job_id": job.id,
    }


# =====================================
# GET VIDEO JOB
# =====================================


@router.get(
    "/{job_id}",
    response_model=JobResponse,
)
def get_video_job(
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
# GET ALL VIDEO JOBS
# =====================================


@router.get(
    "/",
    response_model=list[JobResponse],
)
def get_video_jobs(
    db: Session = Depends(get_db),
):

    return db.query(Job).filter(Job.source_type == "video").all()


# =====================================
# GET RUNTIME STATE
# =====================================


@router.get("/{job_id}/runtime")
async def get_runtime(
    job_id: int,
):

    return runtime_state_manager.get_job(str(job_id))


# =====================================
# UPDATE VIDEO JOB
# =====================================


@router.put(
    "/{job_id}",
    response_model=JobResponse,
)
def update_video_job(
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

    if job_update.name is not None:

        job.name = job_update.name

    if job_update.threshold is not None:

        job.threshold = job_update.threshold

    if job_update.roi is not None:

        job.roi = job_update.roi

    db.commit()

    db.refresh(job)

    return job


# =====================================
# DELETE VIDEO JOB
# =====================================


@router.delete("/{job_id}")
def delete_video_job(
    job_id: int,
    db: Session = Depends(get_db),
):

    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:

        raise HTTPException(
            status_code=404,
            detail="Job not found",
        )

    if os.path.exists(job.source):

        os.remove(job.source)

    if job.output_video_path and os.path.exists(job.output_video_path):
        os.remove(job.output_video_path)

    db.delete(job)

    db.commit()

    return {"message": "Video job deleted successfully"}
