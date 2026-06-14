import time
import random

from app.database.session import (
    SessionLocal,
)

from app.models.pedestrian_models.job_model import Job

from app.models.pedestrian_models.alert_model import Alert

from app.models.pedestrian_models.crowd_metric_model import (
    CrowdMetric,
)

from app.services.result_analytics.crowd_metric_service import (
    CrowdMetricService,
)

# =====================================
# INIT
# =====================================

db = SessionLocal()

crowd_metric_service = CrowdMetricService()

# =====================================
# TEST CONFIG
# =====================================

TEST_DURATION_SECONDS = 20

FPS = 30

# =====================================
# CREATE TEST JOB
# =====================================

job = Job(
    name="Analytics Test Workflow",
    source="fake_video.mp4",
    source_type="video",
    threshold=10,
    status="processing",
    is_active=True,
)

db.add(job)

db.commit()

db.refresh(job)

print(f"[TEST JOB CREATED] " f"Job ID = {job.id}")

# =====================================
# GENERATE FAKE CROWD DATA
# =====================================

print("\n[STARTING METRIC GENERATION]\n")

frame_number = 0

total_frames = TEST_DURATION_SECONDS * FPS

for second in range(TEST_DURATION_SECONDS):

    # =====================================
    # SIMULATE CROWD BEHAVIOR
    # =====================================

    # Fake wave pattern
    # Example:
    # 3 → 5 → 10 → 15 → 8

    crowd_count = random.randint(
        2,
        15,
    )

    # =====================================
    # FRAME POSITION
    # =====================================

    frame_number = second * FPS

    # =====================================
    # SAVE METRIC
    # =====================================

    crowd_metric_service.save_metric(
        db=db,
        job_id=job.id,
        frame_number=frame_number,
        fps=FPS,
        crowd_count=crowd_count,
    )

    print(f"[METRIC SAVED] " f"Time={second}s | " f"Crowd={crowd_count}")

    time.sleep(0.2)

# =====================================
# COMPLETE
# =====================================

job.status = "completed"

db.commit()

print("\n[TEST COMPLETE]")
print(f"[JOB COMPLETED] " f"Job ID = {job.id}")

print("\nNOW TEST:\n")

print(f"GET " f"/results/{job.id}/analytics")

db.close()
