import time
import cv2
from config import SPEED_LIMIT
from log_fines import log_fine
from telegram_alert import send_telegram_alert
from traffic_utils import CentroidTracker, open_traffic_pipeline

ALERT_COOLDOWN_SECONDS = 5.0

car_cascade, video, fps = open_traffic_pipeline("cars.xml", "traffic.mp4")
tracker = CentroidTracker(max_distance=50.0, max_age_frames=int(fps * 2))
alerted_cars = set()
last_alert_time = 0.0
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
        car_id, speed = tracker.match_or_register(cx, cy, frame_id, fps)

        if speed is not None and 20 <= speed <= 150:
            label = f"Speed: {int(speed)} km/h"
            cv2.putText(
                frame, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2
            )

            if log_fine(speed, frame_id, SPEED_LIMIT):
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
                now = time.monotonic()
                if car_id not in alerted_cars and (now - last_alert_time) >= ALERT_COOLDOWN_SECONDS:
                    alert_msg = f"🚨 Speed Alert!\nSpeed: {int(speed)} km/h\nFrame: {frame_id}"
                    send_telegram_alert(alert_msg)
                    alerted_cars.add(car_id)
                    last_alert_time = now
            else:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        else:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 255, 0), 2)

    cv2.imshow("Vehicle Detection with Speed", frame)
    if cv2.waitKey(30) & 0xFF == 27:
        break

video.release()
cv2.destroyAllWindows()
