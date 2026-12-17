from config import SPEED_LIMIT


def log_fine(speed, frame_id, speed_limit=SPEED_LIMIT, log_path="fine_log.txt"):
    """Append an overspeed event to fine_log.txt when speed exceeds speed_limit."""
    if speed > speed_limit:
        with open(log_path, "a", encoding="utf-8") as file:
            file.write(
                f"Overspeed Vehicle Detected - Speed: {speed:.2f} km/h at frame {frame_id}\n"
            )
        return True
    return False


if __name__ == "__main__":
    print(f"Fine logger ready (SPEED_LIMIT={SPEED_LIMIT} km/h).")
