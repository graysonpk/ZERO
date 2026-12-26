import cv2

# Initialize the webcam. '0' is usually the default built-in camera.
# If you have an external USB webcam, you might need to change 0 to 1 or 2.
cap = cv2.VideoCapture(2)

# Check if the webcam opened successfully
if not cap.isOpened():
    print("Error: Could not open webcam.")
    exit()

print("Webcam live feed started. Press 'q' to quit.")

while True:
    # Capture frame-by-frame
    ret, frame = cap.read()

    # If the frame was not grabbed successfully, break the loop
    if not ret:
        print("Error: Can't receive frame. Exiting...")
        break

    # Optional: Flip the frame horizontally for a selfie/mirror view
    # frame = cv2.flip(frame, 1)

    # Display the resulting frame in a window named 'Live Webcam'
    cv2.imshow('Live Webcam', frame)

    # Wait for 1 millisecond and check if the user pressed the 'q' key
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# When everything is done, release the capture and close all windows
cap.release()
cv2.destroyAllWindows()
