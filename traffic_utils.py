import math
import cv2


def estimate_speed(prev_pos, curr_pos, time_diff):
    """Estimate vehicle speed in demo km/h units from pixel displacement and elapsed seconds."""
    if time_diff <= 0:
        return 0.0
    dx = curr_pos[0] - prev_pos[0]
    dy = curr_pos[1] - prev_pos[1]
    distance_pixels = math.hypot(dx, dy)
    return (distance_pixels / time_diff) * 0.1


def open_traffic_pipeline(cascade_path="cars.xml", video_path="traffic.mp4"):
    """Load the Haar cascade and video capture with validated FPS."""
    car_cascade = cv2.CascadeClassifier(cascade_path)
    if car_cascade.empty():
        raise FileNotFoundError(f"Could not load cascade classifier: {cascade_path}")

    video = cv2.VideoCapture(video_path)
    if not video.isOpened():
        raise FileNotFoundError(f"Could not open video file: {video_path}")

    fps = video.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 0:
        fps = 30.0
    return car_cascade, video, fps


class CentroidTracker:
    """Simple nearest-centroid tracker to associate detections across video frames."""

    def __init__(self, max_distance=50.0, max_age_frames=30):
        self.max_distance = max_distance
        self.max_age_frames = max_age_frames
        self.tracks = {}
        self.next_id = 0

    def prune(self, frame_id):
        stale = [
            car_id
            for car_id, (_, _, prev_frame) in self.tracks.items()
            if frame_id - prev_frame > self.max_age_frames
        ]
        for car_id in stale:
            del self.tracks[car_id]

    def match_or_register(self, cx, cy, frame_id, fps):
        best_id = None
        best_dist = self.max_distance
        for car_id, (px, py, prev_frame) in self.tracks.items():
            if prev_frame >= frame_id:
                continue
            dist = math.hypot(cx - px, cy - py)
            if dist < best_dist:
                best_dist = dist
                best_id = car_id

        if best_id is None:
            car_id = self.next_id
            self.next_id += 1
            self.tracks[car_id] = (cx, cy, frame_id)
            return car_id, None

        px, py, prev_frame = self.tracks[best_id]
        time_diff = (frame_id - prev_frame) / fps
        speed = estimate_speed((px, py), (cx, cy), time_diff)
        self.tracks[best_id] = (cx, cy, frame_id)
        return best_id, speed
