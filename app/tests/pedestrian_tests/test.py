# from ultralytics import YOLO
# import cv2

# # Load YOLO model
# model = YOLO("./models/yolov8m.pt")  # Replace with your model path

# # Input CCTV video
# video_path = "./imput.mp4"
# cap = cv2.VideoCapture(video_path)

# # Video properties
# width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
# height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
# fps = int(cap.get(cv2.CAP_PROP_FPS))

# # Output video
# out = cv2.VideoWriter(
#     "output.mp4",
#     cv2.VideoWriter_fourcc(*"mp4v"),
#     fps,
#     (width, height)
# )

# while cap.isOpened():
#     ret, frame = cap.read()
#     if not ret:
#         break

#     # Run YOLO detection
#     results = model(frame)

#     # Process detections
#     for result in results:
#         boxes = result.boxes

#         for box in boxes:
#             cls = int(box.cls[0])

#             # COCO class 0 = person
#             if cls == 0:
#                 x1, y1, x2, y2 = map(int, box.xyxy[0])

#                 # Draw bounding box
#                 cv2.rectangle(frame, (x1, y1), (x2, y2),
#                               (0, 255, 0), 2)

#                 cv2.putText(
#                     frame,
#                     "Person",
#                     (x1, y1 - 10),
#                     cv2.FONT_HERSHEY_SIMPLEX,
#                     0.6,
#                     (0, 255, 0),
#                     2
#                 )

#     out.write(frame)

#     # Optional live view
#     cv2.imshow("Pedestrian Detection", frame)
#     if cv2.waitKey(1) & 0xFF == ord('q'):
#         break

# cap.release()
# out.release()
# cv2.destroyAllWindows()

# print("Output saved as output.mp4")

from ultralytics import YOLO
import cv2

# Load model
model = YOLO("./models/yolov8m.pt")

# COCO classes
PERSON = 0
VEHICLE_CLASSES = [1, 2, 3, 5, 7]  # bicycle, car, motorcycle, bus, truck


def calculate_iou(box1, box2):
    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])
    x2 = min(box1[2], box2[2])
    y2 = min(box1[3], box2[3])

    inter = max(0, x2 - x1) * max(0, y2 - y1)

    area1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
    area2 = (box2[2] - box2[0]) * (box2[3] - box2[1])

    union = area1 + area2 - inter

    return inter / union if union > 0 else 0


cap = cv2.VideoCapture("input.mp4")

width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = int(cap.get(cv2.CAP_PROP_FPS))

out = cv2.VideoWriter(
    "output.mp4",
    cv2.VideoWriter_fourcc(*"mp4v"),
    fps,
    (width, height)
)

while cap.isOpened():
    ret, frame = cap.read()

    if not ret:
        break

    results = model(frame, conf=0.4)

    person_boxes = []
    vehicle_boxes = []

    # Separate persons and vehicles
    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            if cls == PERSON:
                person_boxes.append((x1, y1, x2, y2))

            elif cls in VEHICLE_CLASSES:
                vehicle_boxes.append((x1, y1, x2, y2))

    # Draw only pedestrians
    for person_box in person_boxes:

        ignore = False

        for vehicle_box in vehicle_boxes:
            iou = calculate_iou(person_box, vehicle_box)

            # Person overlaps vehicle
            if iou > 0.15:
                ignore = True
                break

        if not ignore:
            x1, y1, x2, y2 = person_box

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                "Pedestrian",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

    out.write(frame)

    cv2.imshow("Pedestrian Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
out.release()
cv2.destroyAllWindows()

print("Done. Saved as output.mp4")