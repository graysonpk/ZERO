import serial
import cv2
from ultralytics import YOLO
import time

ser = serial.Serial('COM3', 9600)
time.sleep(2)

last_angleX = 90
last_angleY = 90
DEADZONE = 3

def sendX(angle):
    global last_angleX
    angle = max(0, min(180, int(angle)))
    if abs(angle - last_angleX) > DEADZONE:
        ser.write(f"X{angle}\n".encode())
        print(f"X servo: {angle} degrees")
        last_angleX = angle

def sendY(angle):
    global last_angleY
    angle = max(0, min(180, int(angle)))
    if abs(angle - last_angleY) > DEADZONE:
        ser.write(f"Y{angle}\n".encode())
        print(f"Y servo: {angle} degrees")
        last_angleY = angle

model = YOLO("yolov8n.pt")
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

smooth_x = []
smooth_y = []
SMOOTH = 5

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)

    results = model(frame, verbose=False)

    for result in results:
        for box in result.boxes:
            if int(box.cls) == 0:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                center_x = (x1 + x2) // 2
                head_y = y1 + int((y2 - y1) * 0.1)

                frame_w = frame.shape[1]
                frame_h = frame.shape[0]

                angleX = int((center_x / frame_w) * 180)
                angleY = int((head_y / frame_h) * 180)

                smooth_x.append(angleX)
                smooth_y.append(angleY)
                if len(smooth_x) > SMOOTH:
                    smooth_x.pop(0)
                    smooth_y.pop(0)

                avg_x = int(sum(smooth_x) / len(smooth_x))
                avg_y = int(sum(smooth_y) / len(smooth_y))

                sendX(avg_x)
                sendY(avg_y)

                cv2.circle(frame, (center_x, head_y), 8, (0, 0, 255), -1)
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(frame, f"X:{avg_x} Y:{avg_y}",
                            (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

    cv2.imshow("Detection", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()        
cv2.destroyAllWindows()
ser.close()