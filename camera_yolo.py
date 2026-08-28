import cv2
from ultralytics import YOLO

# ------------------------------------------------------------
# LOAD YOLO MODEL
# ------------------------------------------------------------

print("Loading YOLO model...")

model = YOLO("yolo11n.pt")

print("YOLO model loaded.")
print("Starting camera...")


# ------------------------------------------------------------
# OPEN CAMERA
# ------------------------------------------------------------

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("ERROR: Could not open camera.")
    raise SystemExit


# ------------------------------------------------------------
# VEHICLE CLASSES
# COCO:
# 2 = car
# 3 = motorcycle
# 5 = bus
# 7 = truck
# ------------------------------------------------------------

vehicle_classes = {
    2: "car",
    3: "motorcycle",
    5: "bus",
    7: "truck",
}


# ------------------------------------------------------------
# MAIN LOOP
# ------------------------------------------------------------

while True:

    success, frame = camera.read()

    if not success:
        print("ERROR: Could not read camera frame.")
        break

    # --------------------------------------------------------
    # YOLO DETECTION
    # --------------------------------------------------------

    results = model(
        frame,
        verbose=False
    )

    vehicle_count = 0

    counts = {
        "car": 0,
        "motorcycle": 0,
        "bus": 0,
        "truck": 0,
    }

    # --------------------------------------------------------
    # PROCESS DETECTIONS
    # --------------------------------------------------------

    for result in results:

        boxes = result.boxes

        for box in boxes:

            class_id = int(
                box.cls[0].item()
            )

            confidence = float(
                box.conf[0].item()
            )

            if (
                class_id in vehicle_classes
                and confidence >= 0.40
            ):

                vehicle_type = vehicle_classes[
                    class_id
                ]

                vehicle_count += 1

                counts[
                    vehicle_type
                ] += 1

    # --------------------------------------------------------
    # DISPLAY INFORMATION ON FRAME
    # --------------------------------------------------------

    cv2.putText(
        frame,
        f"Vehicles: {vehicle_count}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    cv2.putText(
        frame,
        f"Cars: {counts['car']}",
        (20, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"Motorcycles: {counts['motorcycle']}",
        (20, 110),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"Buses: {counts['bus']}",
        (20, 140),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"Trucks: {counts['truck']}",
        (20, 170),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    # --------------------------------------------------------
    # SHOW CAMERA
    # --------------------------------------------------------

    cv2.imshow(
        "ATLAS - YOLO Traffic Detection",
        frame
    )

    key = cv2.waitKey(1) & 0xFF

    if key == ord("q"):
        break


# ------------------------------------------------------------
# CLEANUP
# ------------------------------------------------------------

camera.release()
cv2.destroyAllWindows()

print("YOLO camera detection stopped.")