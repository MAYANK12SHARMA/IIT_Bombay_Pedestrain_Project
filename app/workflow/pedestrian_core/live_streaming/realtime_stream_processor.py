# app.workflow.pedestrian_core.realtime_stream_processor.py

import time
import cv2
import traceback
import asyncio

from sqlalchemy.orm import Session

from app.models.pedestrian_models.job_model import Job

from app.workflow.pedestrian_core.common.inference_pipeline import (
    InferencePipeline,
)

from app.database.session import (
    SessionLocal,
)

from app.workflow.pedestrian_core.common.event_recorder import (
    EventRecorder,
)

from app.services.pedestrian_services.streaming_services.stream_service import (
    stream_service,
)

from app.services.pedestrian_services.result_analytics.crowd_metric_service import (
    CrowdMetricService,
)

crowd_metric_service = CrowdMetricService()


class RealtimeStreamProcessor:

    def __init__(self):
        """
        Enterprise realtime stream processor.

        Supports:
        - RTSP streams
        - CCTV cameras
        - webcams
        - queue-based streaming
        """

        # =====================================
        # AI INFERENCE PIPELINE
        # =====================================

        self.pipeline = InferencePipeline()

        # =====================================
        # EVENT RECORDER
        # =====================================

        self.event_recorder = EventRecorder()

        # =====================================
        # RESILIENCE CONFIG
        # =====================================

        self.MAX_RETRIES = 10

        self.BASE_RETRY_DELAY = 2

        self.STREAM_TIMEOUT = 30

        self.PROCESS_EVERY_N_FRAMES = 5

    # =====================================
    # MAIN STREAM PROCESSOR
    # =====================================

    def process_stream(self, job_id: int):

        db: Session = SessionLocal()

        cap = None

        try:

            # =====================================
            # FETCH JOB
            # =====================================

            job = db.query(Job).filter(Job.id == job_id).first()

            if not job:

                print(f"[ERROR] Job {job_id} not found")

                return

            # =====================================
            # UPDATE STATUS
            # =====================================

            job.status = "processing"

            db.commit()

            print(f"[STREAM STARTED] {job.name}")

            # =====================================
            # CONFIGURE ROI
            # =====================================

            if job.roi:

                roi = [[p["x"], p["y"]] for p in job.roi["points"]]

                self.pipeline.set_roi(roi)

            # =====================================
            # INITIALIZE STREAM
            # =====================================

            print("[STREAM INITIALIZING]")

            asyncio.run(stream_service.initialize_stream(str(job.id)))

            print("[STREAM INITIALIZED]")

            # =====================================
            # STREAM STATE
            # =====================================

            frame_count = 0

            retry_count = 0

            stream_online = False

            last_frame_time = time.time()

            # =====================================
            # MAIN STREAM LOOP
            # =====================================

            while True:

                # =====================================
                # REFRESH DB STATE
                # =====================================

                db.refresh(job)

                # =====================================
                # MANUAL STOP
                # =====================================

                if not job.is_active:

                    print(f"[STREAM STOPPED] " f"{job.name}")

                    job.status = "stopped"

                    db.commit()

                    break

                # =====================================
                # CONNECT STREAM
                # =====================================

                if cap is None or not cap.isOpened():

                    print("[STREAM CONNECTING]")

                    # Webcam source
                    if job.source_type == "webcam":

                        cap = cv2.VideoCapture(0)

                    # RTSP source
                    else:

                        cap = cv2.VideoCapture(job.source)

                    # =====================================
                    # CONNECTION FAILED
                    # =====================================

                    if not cap.isOpened():

                        retry_count += 1

                        print(
                            f"[STREAM FAILED] "
                            f"Retry "
                            f"{retry_count}/"
                            f"{self.MAX_RETRIES}"
                        )

                        # Camera offline
                        if retry_count >= self.MAX_RETRIES:

                            print("[CAMERA OFFLINE]")

                            job.status = "offline"

                            db.commit()

                            return

                        # Exponential backoff
                        retry_delay = self.BASE_RETRY_DELAY * retry_count

                        print(f"[RETRY IN] " f"{retry_delay}s")

                        time.sleep(retry_delay)

                        continue

                    # =====================================
                    # STREAM CONNECTED
                    # =====================================

                    print("[STREAM CONNECTED]")

                    retry_count = 0

                    stream_online = True

                    last_frame_time = time.time()

                # =====================================
                # READ FRAME
                # =====================================

                ret, frame = cap.read()

                # =====================================
                # STREAM HEARTBEAT
                # =====================================

                current_time = time.time()

                # Frozen stream timeout
                if current_time - last_frame_time > self.STREAM_TIMEOUT:

                    print("[STREAM TIMEOUT]")

                    stream_online = False

                    cap.release()

                    cap = None

                    continue

                # Update heartbeat
                last_frame_time = current_time

                # =====================================
                # DISCONNECTED STREAM
                # =====================================

                if not ret:

                    print("[STREAM DISCONNECTED]")

                    stream_online = False

                    retry_count += 1

                    cap.release()

                    cap = None

                    # Camera offline
                    if retry_count >= self.MAX_RETRIES:

                        print("[CAMERA OFFLINE]")

                        job.status = "offline"

                        db.commit()

                        return

                    # Exponential backoff
                    retry_delay = self.BASE_RETRY_DELAY * retry_count

                    print(f"[RECONNECT IN] " f"{retry_delay}s")

                    time.sleep(retry_delay)

                    continue

                # =====================================
                # FRAME SAMPLING
                # =====================================

                frame_count += 1

                if frame_count % self.PROCESS_EVERY_N_FRAMES != 0:

                    continue

                # =====================================
                # BUFFER FRAME
                # =====================================

                self.event_recorder.buffer_frame(frame)

                # =====================================
                # RUN AI INFERENCE
                # =====================================

                # processed_frame = self.pipeline.process_frame(
                #     frame=frame,
                #     db=db,
                #     job=job,
                #     camera_name=job.name,
                # )

                processed_frame, person_count = self.pipeline.process_frame(
                    frame=frame,
                    db=db,
                    job=job,
                    camera_name=job.name,
                )

                # =====================================
                # SAVE CROWD METRICS
                # =====================================

                fps = cap.get(cv2.CAP_PROP_FPS)

                if fps == 0:
                    fps = 25

                crowd_metric_service.save_metric(
                    db=db,
                    job_id=job.id,
                    frame_number=frame_count,
                    fps=fps,
                    crowd_count=person_count,
                )

                # =====================================
                # CURRENT CROWD COUNT
                # =====================================

                # current_count = self.pipeline.current_person_count
                # we are committing the current_count, as we are using now person_count

                # =====================================
                # EVENT RECORDING
                # =====================================

                if person_count >= job.threshold:

                    fps = cap.get(cv2.CAP_PROP_FPS)

                    if fps == 0:

                        fps = 25

                    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))

                    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

                    self.event_recorder.start_recording(
                        fps=fps,
                        width=width,
                        height=height,
                        camera_name=job.name,
                    )

                # Continue recording
                self.event_recorder.process_frame(processed_frame)

                # =====================================
                # STREAM FRAME
                # =====================================

                try:

                    asyncio.run(
                        stream_service.send_frame(
                            str(job.id),
                            processed_frame,
                        )
                    )

                    print("[FRAME QUEUED]")

                except Exception as e:

                    print(f"[STREAM ERROR] {e}")

                # =====================================
                # HEALTH METRICS
                # =====================================

                if frame_count % 100 == 0:

                    print(
                        f"[HEALTH] "
                        f"Camera={job.name} | "
                        f"Online={stream_online} | "
                        f"Retries={retry_count} | "
                        f"Persons={person_count}"
                    )

        except Exception as e:

            traceback.print_exc()

            # =====================================
            # UPDATE FAILURE
            # =====================================

            if "job" in locals():

                job.status = "failed"

                job.error_message = str(e)

                db.commit()

            print(f"[STREAM FAILED] {e}")

        finally:

            # =====================================
            # STOP STREAM
            # =====================================

            try:

                if "job" in locals():

                    stream_service.stop_stream(str(job.id))

                    print("[STREAM STOPPED]")

            except Exception as e:

                print(f"[STOP STREAM ERROR] {e}")

            # =====================================
            # CLEANUP
            # =====================================

            if cap:

                cap.release()

            db.close()

            print("[STREAM CLEANUP COMPLETE]")
