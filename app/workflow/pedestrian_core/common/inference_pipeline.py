#  app.workflow.pedestrian_core.inference_pipeline.py

import cv2
import numpy as np

from ultralytics import YOLO

from sqlalchemy.orm import Session

from app.config import settings

from app.workflow.pedestrian_core.common.alert_engine import AlertEngine

from app.services.pedestrian_services.alert_service.alert_manager import (
    alert_manager,
)


class InferencePipeline:

    def __init__(self):
        """
        Main AI inference pipeline.

        Responsibilities:
        - YOLO detection
        - ByteTrack tracking
        - ROI processing
        - Crowd counting
        - Alert triggering
        """

        # Load YOLO model
        self.model = YOLO("models/yolov8m.pt")

        # Initialize alert engine
        self.alert_engine = AlertEngine()

        # TEMPORARY ROI
        # Later ROI will come dynamically
        # from frontend/dashboard/database
        self.roi = None

        # Current live person count
        self.current_person_count = 0

    def set_roi(self, roi):
        """
        Dynamically set ROI polygon.

        Example:
        [
            [100,100],
            [500,100],
            [500,400],
            [100,400]
        ]

        Later:
        - ROI will come from frontend
        - ROI will come from database
        - Each camera will have separate ROI
        """

        # roi_points = [
        #     [point["x"], point["y"]]
        #     for point in roi_points
        # ]
        # self.roi = np.array(roi_points, np.int32)

        roi_points = [[point["x"], point["y"]] for point in roi["points"]]

        self.roi = np.array(roi_points, dtype=np.int32)

    def calculate_iou(self, boxA, boxB):

        xA = max(boxA[0], boxB[0])
        yA = max(boxA[1], boxB[1])

        xB = min(boxA[2], boxB[2])
        yB = min(boxA[3], boxB[3])

        inter_area = max(0, xB - xA) * max(0, yB - yA)

        areaA = (boxA[2] - boxA[0]) * (boxA[3] - boxA[1])
        areaB = (boxB[2] - boxB[0]) * (boxB[3] - boxB[1])

        union = areaA + areaB - inter_area

        if union <= 0:
            return 0

        return inter_area / union

    def process_frame(self, frame, db: Session, job):
        """
        Process single frame.

        Flow:
        Frame
          ↓
        Detection
          ↓
        Tracking
          ↓
        ROI Check
          ↓
        Crowd Counting
          ↓
        Alert Trigger
        """

        # # Total persons inside ROI
        # person_count = 0

        # # Run YOLO tracking
        # # results = self.model.track(
        # #     frame, persist=True, classes=[0]  # Detect persons only
        # # )

        # # Draw ROI if available
        # if self.roi is not None:

        #     cv2.polylines(
        #         frame, [self.roi], isClosed=True, color=(0, 0, 255), thickness=2
        #     )

        # # Process detections
        # for r in results:

        #     boxes = r.boxes

        #     # Ensure tracking IDs exist
        #     if boxes.id is not None:

        #         # Convert tracking IDs
        #         track_ids = boxes.id.int().cpu().tolist()

        #         # Loop through detections
        #         for box, track_id in zip(boxes, track_ids):

        #             # Bounding box coordinates
        #             x1, y1, x2, y2 = map(int, box.xyxy[0])

        #             # Calculate center point
        #             cx = int((x1 + x2) / 2)
        #             cy = int((y1 + y2) / 2)

        #             # Default:
        #             # outside ROI
        #             inside = -1

        #             # Check ROI only if available
        #             if self.roi is not None:

        #                 inside = cv2.pointPolygonTest(self.roi, (cx, cy), False)

        #             # Person inside ROI
        #             if inside >= 0:

        #                 person_count += 1

        #                 # Green box
        #                 color = (0, 255, 0)

        #             else:

        #                 # Gray box
        #                 color = (100, 100, 100)

        #             # Draw bounding box
        #             cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

        #             # Draw tracking ID
        #             cv2.putText(
        #                 frame,
        #                 f"ID: {track_id}",
        #                 (x1, y1 - 10),
        #                 cv2.FONT_HERSHEY_SIMPLEX,
        #                 0.7,
        #                 color,
        #                 2,
        #             )

        #             # Draw center point
        #             cv2.circle(frame, (cx, cy), 5, (255, 0, 0), -1)

        # =====================================
        # PERSON COUNT
        # =====================================

        person_count = 0

        # =====================================
        # DETECTION + TRACKING
        # =====================================

        results = self.model.track(
            frame,
            persist=True,
            classes=[0, 1, 2, 3, 5, 7],  # person + vehicles
            verbose=False,
        )

        # =====================================
        # DRAW ROI
        # =====================================

        if self.roi is not None:

            cv2.polylines(
                frame,
                [self.roi],
                isClosed=True,
                color=(0, 0, 255),
                thickness=2,
            )

        # =====================================
        # VEHICLE CLASSES
        # =====================================

        VEHICLE_CLASSES = [1, 2, 3, 5, 7]

        person_boxes = []
        vehicle_boxes = []

        # =====================================
        # SEPARATE PERSONS & VEHICLES
        # =====================================

        for r in results:

            boxes = r.boxes

            if boxes is None:
                continue

            if boxes.id is None:
                continue

            track_ids = boxes.id.int().cpu().tolist()

            for box, track_id in zip(boxes, track_ids):

                cls = int(box.cls[0])

                x1, y1, x2, y2 = map(int, box.xyxy[0])

                bbox = [x1, y1, x2, y2]

                if cls == 0:

                    person_boxes.append(
                        (
                            track_id,
                            bbox,
                        )
                    )

                elif cls in VEHICLE_CLASSES:

                    vehicle_boxes.append(bbox)

        # =====================================
        # PROCESS ONLY PEDESTRIANS
        # =====================================

        for track_id, person_bbox in person_boxes:

            x1, y1, x2, y2 = person_bbox

            # =====================================
            # FOOT POINT
            # =====================================

            foot_x = int((x1 + x2) / 2)
            foot_y = y2

            # =====================================
            # CHECK IF RIDING VEHICLE
            # =====================================

            riding_vehicle = False

            for vx1, vy1, vx2, vy2 in vehicle_boxes:

                if vx1 <= foot_x <= vx2 and vy1 <= foot_y <= vy2:
                    riding_vehicle = True
                    break

            # Ignore riders
            if riding_vehicle:
                continue

            # =====================================
            # ROI CHECK
            # =====================================

            inside = -1

            if self.roi is not None:

                inside = cv2.pointPolygonTest(
                    self.roi,
                    (foot_x, foot_y),
                    False,
                )

            if inside >= 0:

                person_count += 1

                color = (0, 255, 0)

            else:

                color = (100, 100, 100)

            # =====================================
            # DRAW BOX
            # =====================================

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                color,
                2,
            )

            cv2.putText(
                frame,
                f"ID:{track_id}",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2,
            )

            # Draw foot point

            cv2.circle(
                frame,
                (foot_x, foot_y),
                5,
                (255, 0, 0),
                -1,
            )

        # Display crowd count
        cv2.putText(
            frame,
            f"Persons Inside ROI: {person_count}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 255),
            3,
        )

        # Trigger overcrowding alert
        # if person_count > settings.thershold:

        #     # Create alert
        #     alert_manager.trigger_overcrowding_alert(
        #         db=db,
        #         frame=frame,
        #         job=job,
        #         person_count=person_count,
        #         cooldown_seconds=30,
        #     )

        #     # Draw alert text
        #     cv2.putText(
        #         frame,
        #         "ALERT: OVERCROWDING!",
        #         (20, 80),
        #         cv2.FONT_HERSHEY_SIMPLEX,
        #         1,
        #         (0, 0, 255),
        #         3,
        #     )

        # # # Return processed frame
        # return frame

        # =====================================

        # STORE CURRENT COUNT
        # =====================================

        self.current_person_count = person_count

        # =====================================
        # RETURN
        # =====================================

        return frame, person_count
