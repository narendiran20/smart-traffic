import cv2
from config import SPEED_LIMIT
from log_fines import log_fine
from traffic_utils import CentroidTracker, open_traffic_pipeline

car_cascade, video, fps = open_traffic_pipeline("cars.xml", "traffic.mp4")
print("Video FPS:", fps)

tracker = CentroidTracker(max_distance=50.0, max_age_frames=int(fps * 2))
frame_id = 0

while True:
    ret, frame = video.read()
    if not ret:
        break

    frame_id += 1
    tracker.prune(frame_id)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    cars = car_cascade.detectMultiScale(gray, 1.1, 2)

    for (x, y, w, h) in cars:
        cx = x + w // 2
        cy = y + h // 2
        _, speed = tracker.match_or_register(cx, cy, frame_id, fps)

        if speed is not None and 20 <= speed <= 150:
            label = f"Speed: {int(speed)} km/h"
            cv2.putText(
                frame, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2
            )
            if log_fine(speed, frame_id, SPEED_LIMIT):
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
            else:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        else:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 255, 0), 2)

    cv2.imshow("Speed Estimation", frame)
    if cv2.waitKey(30) & 0xFF == 27:
        break

video.release()
cv2.destroyAllWindows()
