import cv2
import requests
import time

from ultralytics import YOLO


# ============================================================
# CONFIGURATION
# ============================================================

FASTAPI_URL = (
    "http://127.0.0.1:8000"
)

TRAFFIC_URL = (
    f"{FASTAPI_URL}/api/traffic/update"
)

FRAME_URL = (
    f"{FASTAPI_URL}/api/camera/frame"
)

CONFIDENCE_THRESHOLD = 0.40

MIN_GREEN = 20.0
MAX_GREEN = 60.0

# Send camera frames to dashboard
# at approximately 10 frames per second.
FRAME_SEND_INTERVAL = 0.10


# ============================================================
# LOAD YOLO
# ============================================================

print("Loading YOLO model...")

model = YOLO(
    "yolo11n.pt"
)

print("YOLO model loaded.")
print("Starting camera...")


# ============================================================
# OPEN CAMERA
# ============================================================

camera = cv2.VideoCapture(
    0,
    cv2.CAP_DSHOW
)

if not camera.isOpened():

    print(
        "ERROR: Could not open camera."
    )

    raise SystemExit


# ============================================================
# VEHICLE CLASSES
# ============================================================

vehicle_classes = {
    2: "car",
    3: "motorcycle",
    5: "bus",
    7: "truck"
}


# ============================================================
# CALCULATE GREEN TIME
# ============================================================

def calculate_green_time(
    heavy_traffic,
    light_traffic
):

    total = (
        heavy_traffic
        + light_traffic
    )

    if total <= 0:

        return 30.0

    difference_ratio = (
        heavy_traffic
        - light_traffic
    ) / total

    green_time = (
        30.0
        + (
            30.0
            * difference_ratio
        )
    )

    return max(
        MIN_GREEN,
        min(
            MAX_GREEN,
            green_time
        )
    )


# ============================================================
# SEND TRAFFIC DATA
# ============================================================

def send_traffic_data(data):

    try:

        requests.post(
            TRAFFIC_URL,
            json=data,
            timeout=0.3
        )

    except requests.RequestException:

        pass


# ============================================================
# SEND CAMERA FRAME
# ============================================================

def send_camera_frame(frame):

    try:

        success, encoded = cv2.imencode(
            ".jpg",
            frame,
            [
                cv2.IMWRITE_JPEG_QUALITY,
                70
            ]
        )

        if not success:
            return

        requests.post(
            FRAME_URL,
            data=encoded.tobytes(),
            headers={
                "Content-Type":
                "image/jpeg"
            },
            timeout=0.3
        )

    except requests.RequestException:

        pass


# ============================================================
# MAIN LOOP
# ============================================================

last_frame_send = 0.0

while True:

    success, frame = camera.read()

    if not success:

        print(
            "ERROR: Could not read camera frame."
        )

        break


    height, width = frame.shape[:2]

    center_x = width // 2
    center_y = height // 2


    # ========================================================
    # COUNTERS
    # ========================================================

    north_count = 0
    south_count = 0
    east_count = 0
    west_count = 0

    total_count = 0


    # ========================================================
    # YOLO DETECTION
    # ========================================================

    results = model(
        frame,
        verbose=False
    )


    for result in results:

        if result.boxes is None:

            continue


        for box in result.boxes:

            class_id = int(
                box.cls[0].item()
            )

            confidence = float(
                box.conf[0].item()
            )


            if (
                class_id
                not in vehicle_classes
                or confidence
                < CONFIDENCE_THRESHOLD
            ):

                continue


            x1, y1, x2, y2 = (
                box.xyxy[0].tolist()
            )


            # Vehicle center

            vehicle_x = int(
                (x1 + x2) / 2
            )

            vehicle_y = int(
                (y1 + y2) / 2
            )


            total_count += 1


            # =================================================
            # APPROACH ESTIMATION
            # =================================================

            if vehicle_y < center_y // 2:

                north_count += 1

            elif vehicle_y > center_y + (
                center_y // 2
            ):

                south_count += 1

            elif vehicle_x < center_x:

                west_count += 1

            else:

                east_count += 1


            # =================================================
            # DRAW BOX
            # =================================================

            cv2.rectangle(
                frame,
                (
                    int(x1),
                    int(y1)
                ),
                (
                    int(x2),
                    int(y2)
                ),
                (0, 255, 0),
                2
            )


            label = (
                f"{vehicle_classes[class_id]} "
                f"{confidence:.2f}"
            )


            cv2.putText(
                frame,
                label,
                (
                    int(x1),
                    max(
                        20,
                        int(y1) - 5
                    )
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                1
            )


    # ========================================================
    # TRAFFIC DEMAND
    # ========================================================

    ns_traffic = (
        north_count
        + south_count
    )

    ew_traffic = (
        east_count
        + west_count
    )


    # ========================================================
    # ADAPTIVE DECISION
    # ========================================================

    if ns_traffic > ew_traffic:

        priority = "North-South"

        green_time = calculate_green_time(
            ns_traffic,
            ew_traffic
        )

        phase = 0

    elif ew_traffic > ns_traffic:

        priority = "East-West"

        green_time = calculate_green_time(
            ew_traffic,
            ns_traffic
        )

        phase = 2

    else:

        priority = "Balanced"

        green_time = 30.0

        phase = 0


    # ========================================================
    # DRAW INFORMATION
    # ========================================================

    cv2.line(
        frame,
        (center_x, 0),
        (center_x, height),
        (255, 255, 255),
        1
    )

    cv2.line(
        frame,
        (0, center_y),
        (width, center_y),
        (255, 255, 255),
        1
    )


    cv2.putText(
        frame,
        f"NORTH: {north_count}",
        (20, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"SOUTH: {south_count}",
        (20, height - 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"WEST: {west_count}",
        (width - 180, center_y - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"EAST: {east_count}",
        (width - 180, center_y + 25),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"TOTAL: {total_count}",
        (20, 70),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"PRIORITY: {priority}",
        (20, 105),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"GREEN: {green_time:.1f}s",
        (20, 140),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 255),
        2
    )


    # ========================================================
    # SEND TRAFFIC DATA
    # ========================================================

    dashboard_data = {

        "north": north_count,
        "south": south_count,
        "east": east_count,
        "west": west_count,

        "ns_traffic": ns_traffic,
        "ew_traffic": ew_traffic,

        "priority": priority,

        "green_time": round(
            green_time,
            1
        ),

        "phase": phase,

        "source": "camera"
    }


    send_traffic_data(
        dashboard_data
    )


    # ========================================================
    # SEND FRAME PERIODICALLY
    # ========================================================

    now = time.time()

    if (
        now - last_frame_send
        >= FRAME_SEND_INTERVAL
    ):

        send_camera_frame(
            frame
        )

        last_frame_send = now


    # ========================================================
    # SHOW LOCAL CAMERA WINDOW
    # ========================================================

    cv2.imshow(
        "ATLAS - YOLO Camera",
        frame
    )

    key = cv2.waitKey(1) & 0xFF

    if key == ord("q"):

        break


# ============================================================
# CLEANUP
# ============================================================

camera.release()

cv2.destroyAllWindows()

print(
    "Camera detection stopped."
)