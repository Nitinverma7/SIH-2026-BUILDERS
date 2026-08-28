import cv2
import time

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("ERROR: Could not open camera.")
    raise SystemExit

print("Camera opened successfully.")

# Give Windows a moment to initialize the camera
time.sleep(2)

success, frame = camera.read()

if not success or frame is None:
    print("ERROR: Camera opened, but no frame was received.")
    camera.release()
    raise SystemExit

print(
    f"Frame received: "
    f"{frame.shape[1]} x {frame.shape[0]}"
)

cv2.namedWindow(
    "ATLAS Camera Test",
    cv2.WINDOW_NORMAL
)

while True:

    success, frame = camera.read()

    if not success:
        print("ERROR: Failed to read frame.")
        break

    cv2.imshow(
        "ATLAS Camera Test",
        frame
    )

    # 30 ms between frames
    key = cv2.waitKey(30) & 0xFF

    if key == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()

print("Camera test finished.")