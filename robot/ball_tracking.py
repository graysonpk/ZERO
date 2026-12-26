import cv2
import numpy as np

# Starting guess for orange in HSV (hue, saturation, brightness)
lower = np.array([5, 120, 100])
upper = np.array([22, 255, 255])
hsv = None


def pick_color(event, x, y, flags, param):
    """Click on the ball to learn its color in your lighting."""
    global lower, upper
    if event == cv2.EVENT_LBUTTONDOWN and hsv is not None:
        patch = hsv[max(y - 5, 0):y + 6, max(x - 5, 0):x + 6].reshape(-1, 3)
        h, s, v = np.median(patch, axis=0).astype(int)
        lower = np.array([max(h - 8, 0), max(s - 80, 60), max(v - 110, 50)])
        upper = np.array([min(h + 8, 179), 255, 255])


def find_ball(hsv_img):
    """Return (center_x, center_y, radius) and the mask."""
    mask = cv2.inRange(hsv_img, lower, upper)        # white = orange pixels
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)                  # remove specks
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)   # fill holes

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    best, best_area = None, 200                      # ignore tiny blobs
    for c in contours:
        hull = cv2.convexHull(c)                     # patches dents from glare
        area = cv2.contourArea(hull)
        edge = cv2.arcLength(hull, True)
        if area > best_area and 4 * np.pi * area / edge ** 2 > 0.75:       # round enough
            best, best_area = hull, area

    if best is None:
        return None, mask
    m = cv2.moments(best)
    cx, cy = m["m10"] / m["m00"], m["m01"] / m["m00"]
    r = np.sqrt(best_area / np.pi)
    return (cx, cy, r), mask


def main():
    global hsv
    cam = cv2.VideoCapture(0)                        # try 1 for a USB webcam
    cv2.namedWindow("Ball")
    cv2.setMouseCallback("Ball", pick_color)

    while True:
        ok, frame = cam.read()
        if not ok:
            break
        hsv = cv2.cvtColor(cv2.GaussianBlur(frame, (5, 5), 0), cv2.COLOR_BGR2HSV)
        ball, mask = find_ball(hsv)

        if ball is not None:
            x, y, r = [int(round(n)) for n in ball]
            cv2.circle(frame, (x, y), r, (0, 255, 0), 1)
            cv2.circle(frame, (x, y), 6, (0, 0, 255), -1)          # red center dot
            for px, py in [(x - r, y), (x + r, y), (x, y - r), (x, y + r)]:
                cv2.circle(frame, (px, py), 4, (255, 0, 0), -1)    # edge dots
            cv2.putText(frame, f"x={x} y={y} diameter={2 * r}px", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        cv2.imshow("Ball", frame)
        cv2.imshow("Mask", mask)
        if cv2.waitKey(1) == ord("q"):
            break

    cam.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()