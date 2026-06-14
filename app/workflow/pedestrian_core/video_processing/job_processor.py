# app.workflow.pedestrian_core.job_processor.py

import os
import cv2
import time
import traceback
import subprocess
import numpy as np
from sqlalchemy.orm import Session

from app.database import db
from app.models.pedestrian_models.job_model import Job

from app.workflow.pedestrian_core.common.inference_pipeline import InferencePipeline

from app.services.pedestrian_services.alert_service.alert_manager import (
    alert_manager,
)

from app.database.session import (
    SessionLocal,
)

from app.services.pedestrian_services.streaming_services.runtime_state import (
    runtime_state_manager,
)

from app.services.pedestrian_services.runtime_metrics import (
    RuntimeMetrics,
)


from app.services.pedestrian_services.result_analytics.crowd_metric_service import (
    CrowdMetricService,
)

# =====================================
#  Instance of CrowdMetricService
# =====================================

crowd_metric_service = CrowdMetricService()


class JobProcessor:

    def __init__(self):

        # =====================================
        # AI PIPELINE
        # =====================================

        self.pipeline = InferencePipeline()

        # =====================================
        # CLIENT WAIT CONFIG
        # =====================================

        self.CLIENT_TIMEOUT = 15

    def process_job(self, job_id: int):
        """
        Main processing engine.

        Enterprise Realtime Architecture:
        - async websocket runtime
        - queue-based streaming
        - live frontend runtime
        - client handshake system
        - stable lifecycle management
        """

        cap = None

        out = None

        db: Session = SessionLocal()

        try:

            # =====================================
            # FETCH JOB
            # =====================================

            job = db.query(Job).filter(Job.id == job_id).first()

            if not job:

                print(f"[JOB NOT FOUND] {job_id}")

                return

            # =====================================
            # UPDATE STATUS
            # =====================================

            job.status = "processing"

            # job.error_message = None

            db.commit()

            print(f"[JOB PROCESSING] {job.name}")

            # =====================================
            # ROI CONFIGURATION
            # =====================================

            if job.roi:

                self.pipeline.set_roi(job.roi)

                print("[ROI CONFIGURED]")

            # =====================================
            # VIDEO SOURCE
            # =====================================

            source = job.source

            # Webcam support
            if source == "0":

                source = 0

            cap = cv2.VideoCapture(source)

            if not cap.isOpened():

                raise Exception("Failed to open source")

            print(f"[VIDEO OPENED] {source}")

            # =====================================
            # TOTAL FRAMES
            # =====================================

            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

            print(f"[TOTAL FRAMES] " f"{total_frames}")

            # =====================================
            # OUTPUT CONFIG
            # =====================================

            os.makedirs(
                "outputs/processed_videos",
                exist_ok=True,
            )

            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))

            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

            fps = cap.get(cv2.CAP_PROP_FPS)

            if fps == 0:

                fps = 25

            runtime_state_manager.initialize_job(
                str(job.id),
                total_frames=total_frames,
            )

            temp_filename = f"job_{job.id}_temp.mp4"

            temp_output_path = os.path.join(
                "outputs/processed_videos",
                temp_filename,
            )

            final_filename = f"job_{job.id}_output.mp4"

            final_output_path = os.path.join(
                "outputs/processed_videos",
                final_filename,
            )

            fourcc = cv2.VideoWriter_fourcc(*"mp4v")

            out = cv2.VideoWriter(
                temp_output_path,
                fourcc,
                fps,
                (width, height),
            )

            # =====================================
            # SAVE OUTPUT PATH
            # =====================================

            job.output_video_path = final_output_path

            db.commit()

            print(f"[OUTPUT VIDEO] {final_output_path}")

            # =====================================
            # RUNTIME METRICS
            # =====================================

            processed_frames = 0

            start_time = time.time()

            last_runtime_update = time.time()

            # =====================================
            # PROCESSING LOOP
            # =====================================

            while True:

                # =====================================
                # REFRESH JOB
                # =====================================

                db.refresh(job)

                # =====================================
                # MANUAL STOP
                # =====================================

                if not job.is_active:

                    print(f"[JOB STOPPED] {job.name}")

                    runtime_state_manager.update_job(
                        str(job.id),
                        processed_frames=processed_frames,
                        total_frames=total_frames,
                        progress_percent=0,
                        estimated_time_remaining=0,
                        fps=0,
                        status="stopped",
                    )

                    job.status = "stopped"

                    db.commit()

                    break

                # =====================================
                # READ FRAME
                # =====================================

                ret, frame = cap.read()

                # =====================================
                # VIDEO COMPLETED
                # =====================================

                if not ret:

                    print(f"[JOB COMPLETED] {job.name}")

                    break

                # =====================================
                # AI INFERENCE
                # =====================================

                processed_frame, person_count = self.pipeline.process_frame(
                    frame=frame,
                    db=db,
                    job=job,
                )

                # =====================================
                # ALERT CHECK
                # =====================================
                try:
                    if person_count > job.threshold:

                        alert_manager.trigger_overcrowding_alert(
                            db=db,
                            frame=processed_frame,
                            job=job,
                            person_count=person_count,
                            cooldown_seconds=30,
                        )

                        cv2.putText(
                            frame,
                            "ALERT: OVERCROWDING!",
                            (20, 80),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            1,
                            (0, 0, 255),
                            3,
                        )
                except Exception as e:
                    print(f"[ALERT ERROR] {e}")

                # =====================================
                # SAVE CROWD METRICS
                # =====================================

                crowd_metric_service.save_metric(
                    db=db,
                    job_id=job.id,
                    frame_number=processed_frames,
                    fps=fps,
                    crowd_count=person_count,
                )

                # =====================================
                # SAVE OUTPUT VIDEO
                # =====================================

                processed_frame = np.ascontiguousarray(processed_frame)

                if (
                    processed_frame.shape[1] != width
                    or processed_frame.shape[0] != height
                ):

                    processed_frame = cv2.resize(
                        processed_frame,
                        (
                            width,
                            height,
                        ),
                    )

                out.write(processed_frame)

                # =====================================
                # UPDATE COUNTERS
                # =====================================

                processed_frames += 1

                # =====================================
                # UPDATE RUNTIME EVERY 2 SEC
                # =====================================

                if time.time() - last_runtime_update >= 2:

                    progress = RuntimeMetrics.calculate_progress(
                        processed_frames,
                        total_frames,
                    )

                    eta = RuntimeMetrics.calculate_eta(
                        start_time,
                        processed_frames,
                        total_frames,
                    )

                    fps_runtime = RuntimeMetrics.calculate_fps(
                        start_time,
                        processed_frames,
                    )

                    runtime_state_manager.update_job(
                        str(job.id),
                        processed_frames=processed_frames,
                        total_frames=total_frames,
                        progress_percent=progress,
                        estimated_time_remaining=eta,
                        fps=fps_runtime,
                        status="processing",
                    )

                    last_runtime_update = time.time()

            # =====================================
            # RELEASE WRITER
            # =====================================

            if out is not None:

                out.release()

                out = None

            # =====================================
            # CONVERT VIDEO TO H264
            # =====================================

            print("[CONVERTING VIDEO TO H264]")

            try:

                subprocess.run(
                    [
                        "ffmpeg",
                        "-y",
                        "-i",
                        temp_output_path,
                        "-c:v",
                        "libx264",
                        "-pix_fmt",
                        "yuv420p",
                        final_output_path,
                    ],
                    check=True,
                )

                print("[VIDEO CONVERSION COMPLETE]")

            except Exception as e:

                print(f"[FFMPEG ERROR] {e}")

            # =====================================
            # REMOVE TEMP FILE
            # =====================================

            if os.path.exists(temp_output_path):

                os.remove(temp_output_path)

                print("[TEMP VIDEO REMOVED]")

            # =====================================
            # FINAL SUCCESS STATUS
            # =====================================

            runtime_state_manager.update_job(
                str(job.id),
                processed_frames=processed_frames,
                total_frames=total_frames,
                progress_percent=100,
                estimated_time_remaining=0,
                fps=0,
                status="completed",
            )

            job.status = "completed"

            db.commit()

            print(f"[JOB SUCCESSFULLY COMPLETED] {job.name}")
        except Exception as e:

            traceback.print_exc()

            print(f"[JOB FAILED] {e}")

            if "job" in locals():

                runtime_state_manager.update_job(
                    str(job.id),
                    processed_frames=0,
                    total_frames=0,
                    progress_percent=0,
                    estimated_time_remaining=0,
                    fps=0,
                    status="failed",
                )

                job.status = "failed"

                job.error_message = str(e)

                db.commit()
