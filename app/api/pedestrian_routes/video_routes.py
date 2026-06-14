# import os
# import shutil
# import uuid

# from fastapi import APIRouter
# from fastapi import UploadFile
# from fastapi import File
# from fastapi import Depends
# from fastapi import BackgroundTasks
# from fastapi import HTTPException

# from sqlalchemy.orm import Session

# from app.database.db import get_db

# from app.models.job_model import Job

# from app.core.job_processor import JobProcessor

# router = APIRouter()

# # Global processor
# job_processor = JobProcessor()

# # Allowed extensions
# ALLOWED_EXTENSIONS = [".mp4", ".avi", ".mov", ".mkv"]


# # ==========================================
# # UPLOAD VIDEO
# # ==========================================


# @router.post("/upload")
# async def upload_video(
#     background_tasks: BackgroundTasks,
#     file: UploadFile = File(...),
#     db: Session = Depends(get_db),
# ):

#     # Validate extension
#     ext = os.path.splitext(file.filename)[1].lower()

#     if ext not in ALLOWED_EXTENSIONS:

#         raise HTTPException(status_code=400, detail="Unsupported video format")

#     # Create uploads directory
#     os.makedirs("uploads/videos", exist_ok=True)

#     # Unique filename
#     unique_name = f"{uuid.uuid4()}{ext}"

#     # Full save path
#     file_path = os.path.join("uploads/videos", unique_name)

#     # Save uploaded video
#     with open(file_path, "wb") as buffer:

#         shutil.copyfileobj(file.file, buffer)

#     # Create processing job
#     new_job = Job(
#         name=file.filename, source=file_path, source_type="video", status="pending"
#     )

#     # Save to DB
#     db.add(new_job)

#     db.commit()

#     db.refresh(new_job)

#     # Start async processing
#     background_tasks.add_task(job_processor.process_job, new_job.id)

#     # =====================================
#     # FUTURE REDIS + CELERY
#     # =====================================

#     # Later replace with:
#     #
#     # process_job.delay(new_job.id)
#     #
#     # using Redis broker.

#     return {
#         "message": "Video uploaded successfully",
#         "job_id": new_job.id,
#         "filename": unique_name,
#         "status": "processing",
#     }
