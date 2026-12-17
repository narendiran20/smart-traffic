import sqlite3
import time
import cv2
from config import SPEED_LIMIT
from traffic_utils import CentroidTracker, open_traffic_pipeline

car_cascade, video, fps = open_traffic_pipeline("cars.xml", "traffic.mp4")
tracker = CentroidTracker(max_distance=50.0, max_age_frames=int(fps * 2))
frame_id = 0

with sqlite3.connect("traffic_data.db") as conn:
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS vehicle_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            speed REAL
        )
        """
    )
    conn.commit()

    while True:
        ret, frame = video.read()
        if not ret:
            break

        frame_id += 1
        tracker.prune(frame_id)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        cars = car_cascade.detectMultiScale(gray, 1.1, 2)
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

        for (x, y, w, h) in cars:
            cx = x + w // 2
            cy = y + h // 2
            _, speed = tracker.match_or_register(cx, cy, frame_id, fps)

            if speed is not None and 20 <= speed <= 150:
                cursor.execute(
                    "INSERT INTO vehicle_log (timestamp, speed) VALUES (?, ?)",
                    (timestamp, speed),
                )
                label = f"Speed: {int(speed)} km/h"
                cv2.putText(
                    frame, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2
                )
                color = (0, 0, 255) if speed > SPEED_LIMIT else (0, 255, 0)
                cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
            else:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 255, 0), 2)

        conn.commit()
        cv2.imshow("Vehicle Speed Logging", frame)
        if cv2.waitKey(30) & 0xFF == 27:
            break

video.release()
cv2.destroyAllWindows()
