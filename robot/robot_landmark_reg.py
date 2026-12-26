import cv2
import numpy as np
import math
def get_xy(marker_id, corners, ids):
    if ids is None or marker_id not in ids:
        return None
    i = ids.flatten().tolist().index(marker_id)
    center = corners[i][0].mean(axis=0)
    x, y = center.astype(int).tolist()
    return x, y

def update(marker_id):
    pos = get_xy(marker_id, corners, ids)
    if pos is not None:                  # only save if seen
        lastpos[marker_id] = pos
    if lastpos[marker_id] is not None:   # draw a dot
        cv2.circle(frame, lastpos[marker_id], 5, (0, 0, 255), -1)
        cv2.circle(black, lastpos[marker_id], 5, (0, 0, 255), -1)
def draw_link(a, b):
    if lastpos[a] is not None and lastpos[b] is not None:
        cv2.line(frame, lastpos[a], lastpos[b], (255, 0, 0), 3)
        cv2.line(black, lastpos[a], lastpos[b], (255, 0, 0), 3)

def getAngle(p1,p2):
    #math.degrees(math.atan(1))   
    if lastpos[p1] is None or lastpos[p2] is None:     # marker never seen
        return None
    x1, y1 = lastpos[p1]
    x2, y2 = lastpos[p2]
    xf = x2-x1
    yf = y1-y2
    angle = math.degrees(math.atan2(yf,xf))
    return angle
d = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
detector = cv2.aruco.ArucoDetector(d)
cam = cv2.VideoCapture(0)
lastpos = [None] * 7

while True:
    ok, frame = cam.read()
    if not ok:
        break

    
    corners, ids, _ = detector.detectMarkers(frame)
    cv2.aruco.drawDetectedMarkers(frame, corners, ids)
    black = np.zeros_like(frame)

    update(0)
    update(1)
    update(2)
    update(3) 
    update(4)
    update(5)
    update(6)

    #draw
    draw_link(0, 1)
    draw_link(1, 2)
    draw_link(2, 3)
    draw_link(3, 4)
    draw_link(4, 5)
    draw_link(5, 6)

    #draw on black screen
    draw_link(0, 1)
    draw_link(1, 2)
    draw_link(2, 3)
    draw_link(3, 4)
    draw_link(4, 5)
    draw_link(5, 6)

    #print(lastpos)
    print("*"*50)
    print("Angle joint 1",getAngle(1,2))
    print("*"*50)
    cv2.imshow("Camera", frame)
    cv2.imshow("BlackScreen",black)
    if cv2.waitKey(1) == ord('q'):
        break

cam.release()
cv2.destroyAllWindows()