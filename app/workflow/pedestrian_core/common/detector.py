# app.workflow.pedestrian_core.detector.py

from ultralytics import YOLO


class PersonDetector:

    def __init__(
        self,
        model_path: str = "models/yolov8m.pt"
    ):

        # Load YOLO model
        self.model = YOLO(model_path)

    def detect_and_track(
        self,
        frame
    ):

        # Run tracking
        results = self.model.track(
            frame,
            persist=True,
            classes=[0]  # person only
        )

        return results