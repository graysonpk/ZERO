from pathlib import Path
import time

import cv2
import mediapipe as mp


def draw_connections(frame, landmarks, connections, color, thickness=1):
    height, width = frame.shape[:2]
    for connection in connections:
        start = landmarks[connection.start]
        end = landmarks[connection.end]
        start_point = (int(start.x * width), int(start.y * height))
        end_point = (int(end.x * width), int(end.y * height))
        cv2.line(frame, start_point, end_point, color, thickness)


camera_dir = Path(__file__).resolve().parent
hand_model = camera_dir / "hand_landmarker.task"
face_model = camera_dir / "face_landmarker.task"
vision = mp.tasks.vision
running_mode = vision.RunningMode.VIDEO

hand_options = vision.HandLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(model_asset_path=str(hand_model)),
    running_mode=running_mode,
    num_hands=2,
)
face_options = vision.FaceLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(model_asset_path=str(face_model)),
    running_mode=running_mode,
    num_faces=2,
)

with (
    vision.HandLandmarker.create_from_options(hand_options) as hands,
    vision.FaceLandmarker.create_from_options(face_options) as faces,
):
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap.release()
        raise RuntimeError("Could not open webcam.")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                raise RuntimeError("Could not read frame from webcam.")

            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
            timestamp_ms = time.monotonic_ns() // 1_000_000

            hand_result = hands.detect_for_video(image, timestamp_ms)
            face_result = faces.detect_for_video(image, timestamp_ms)

            for index, landmarks in enumerate(hand_result.hand_landmarks):
                draw_connections(
                    frame,
                    landmarks,
                    vision.HandLandmarksConnections.HAND_CONNECTIONS,
                    (0, 255, 0),
                    2,
                )
                label = hand_result.handedness[index][0].category_name
                wrist = landmarks[0]
                wrist_point = (int(wrist.x * frame.shape[1]), int(wrist.y * frame.shape[0]))
                cv2.putText(
                    frame,
                    f"{label} hand",
                    (wrist_point[0], max(wrist_point[1] - 12, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2,
                )

            for landmarks in face_result.face_landmarks:
                draw_connections(
                    frame,
                    landmarks,
                    vision.FaceLandmarksConnections.FACE_LANDMARKS_TESSELATION,
                    (180, 120, 80),
                )
                draw_connections(
                    frame,
                    landmarks,
                    vision.FaceLandmarksConnections.FACE_LANDMARKS_CONTOURS,
                    (0, 200, 255),
                    2,
                )

            cv2.imshow("Hand and Face Landmarks", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
