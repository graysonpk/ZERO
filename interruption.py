import cv2
import time
import os
from ultralytics import YOLO
import shutil
from tools.tools import get_current_track
from tools.Calender import get_events, parse_calendar_features
import sqlite3
from datetime import datetime
import random

yolo_model = YOLO("yolov8n.pt")
os.makedirs("presence_data/person", exist_ok=True)
os.makedirs("presence_data/no_person", exist_ok=True)

def person_check(filename):
    results = yolo_model(filename, verbose=False)
    for result in results:
        for box in result.boxes:
            if int(box.cls) == 0:
                return True
    return False

def take_photos():
    try:
        cap = cv2.VideoCapture(1, cv2.CAP_DSHOW)
        
        if not cap.isOpened():
            print("Camera not connected — assuming person is in room")
            return True

        # warmup
        for _ in range(30):
            cap.read()
            time.sleep(0.1)

        photos = []
        for i in range(8):
            ret, frame = cap.read()
            if ret:
                filename = f"picture_{i}.jpg"
                cv2.imwrite(filename, frame)
                if i < 6:
                    os.remove(filename)
                else:
                    photos.append(filename)
            time.sleep(0.3)

        cap.release()

        if len(photos) < 2:
            print("Not enough photos — assuming person is in room")
            return True

        results = []
        for photo in photos:
            result = person_check(photo)
            results.append(result)
            folder = "presence_data/person" if result else "presence_data/no_person"
            shutil.move(photo, f"{folder}/{photo}")

        if results[0] and results[1]:
            return True
        elif results[0] or results[1]:
            return True
        else:
            return False

    except Exception as e:
        print(f"Camera error: {e} — assuming person is in room")
        return True

def get_full_context():
    events_text = get_events()
    calendar_features = parse_calendar_features(events_text)

    return {
        "hour": datetime.now().hour,
        "minute": datetime.now().minute,
        "day_of_week": datetime.now().weekday(),
        "minutes_until_next_grayson_event": min(calendar_features["minutes_until_next_grayson_event"], 999),
        "minutes_until_any_event": min(calendar_features["minutes_until_any_event"], 999),
        "grayson_events_today": calendar_features["grayson_events_today"],
        "total_events_today": calendar_features["total_events_today"],
        "has_event_in_30_mins": calendar_features["has_event_in_30_mins"],
        "has_event_in_15_mins": calendar_features["has_event_in_15_mins"],
        "currently_in_event": calendar_features["currently_in_event"],
        "next_grayson_event_name": calendar_features["next_grayson_event_name"],
        "person_in_room": 1 if take_photos() else 0,
        "music_playing": 1 if get_current_track() != "Nothing is playing" else 0,
    }

def init_context_db():
    conn = sqlite3.connect("zero_context.db")
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS context_log")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS context_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            hour INTEGER,
            minute INTEGER,
            day_of_week INTEGER,
            minutes_until_next_grayson_event REAL,
            minutes_until_any_event REAL,
            grayson_events_today INTEGER,
            total_events_today INTEGER,
            has_event_in_30_mins INTEGER,
            has_event_in_15_mins INTEGER,
            currently_in_event INTEGER,
            next_grayson_event_name TEXT,
            person_in_room INTEGER,
            music_playing INTEGER
        )
    """)
    conn.commit()
    conn.close()

def save_context(context):
    conn = sqlite3.connect("zero_context.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO context_log VALUES (NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        context["hour"],
        context["minute"],
        context["day_of_week"],
        context["minutes_until_next_grayson_event"],
        context["minutes_until_any_event"],
        context["grayson_events_today"],
        context["total_events_today"],
        context["has_event_in_30_mins"],
        context["has_event_in_15_mins"],
        context["currently_in_event"],
        context["next_grayson_event_name"],
        context["person_in_room"],
        context["music_playing"],
    ))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_context_db()
    context = get_full_context()
    save_context(context)
    print("Context saved!")
    for key, value in context.items():
        print(f"  {key}: {value}")