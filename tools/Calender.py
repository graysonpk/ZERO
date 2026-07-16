from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
import pickle
import os
from datetime import datetime, timedelta
import pytz

SCOPES = ['https://www.googleapis.com/auth/calendar']

def get_calendar_service():
    creds = None
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(os.path.join(os.path.dirname(__file__), 'credentials.json'), SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    return build('calendar', 'v3', credentials=creds)

def get_events() -> str:
    try:
        service = get_calendar_service()
        now = datetime.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        tomorrow_end = (now + timedelta(days=2)).replace(hour=0, minute=0, second=0, microsecond=0)
        local_tz = pytz.timezone("America/Los_Angeles")
        time_min = local_tz.localize(today_start).isoformat()
        time_max = local_tz.localize(tomorrow_end).isoformat()

        calendars = service.calendarList().list().execute()
        all_events = []

        for calendar in calendars['items']:
            events_result = service.events().list(
                calendarId=calendar['id'],
                timeMin=time_min,
                timeMax=time_max,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            for event in events_result.get('items', []):
                event['_calendar_name'] = calendar['summary']
                all_events.append(event)

        if not all_events:
            return "No upcoming events today or tomorrow."

        def event_sort_key(event):
            dt = event['start'].get('dateTime', event['start'].get('date'))
            return dt[:10] + (dt[10:] if 'T' in dt else 'T00:00:00')

        all_events.sort(key=event_sort_key)

        today_str = now.strftime("%Y-%m-%d")
        tomorrow_str = (now + timedelta(days=1)).strftime("%Y-%m-%d")

        today_events = []
        tomorrow_events = []

        for event in all_events:
            start = event['start'].get('dateTime', event['start'].get('date'))
            calendar_name = event.get('_calendar_name', 'Primary')
            line = f"{start}: {event['summary']} ({calendar_name})"
            if start.startswith(today_str):
                today_events.append(line)
            elif start.startswith(tomorrow_str):
                tomorrow_events.append(line)

        output = []
        if today_events:
            output.append("TODAY:")
            output.extend(today_events)
        if tomorrow_events:
            output.append("\nTOMORROW:")
            output.extend(tomorrow_events)

        return "\n".join(output) if output else "No events found."

    except Exception as e:
        return f"Error: {e}"

def parse_calendar_features(events_text):
    now = datetime.now()

    features = {
        "minutes_until_next_grayson_event": 9999,
        "minutes_until_any_event": 9999,
        "grayson_events_today": 0,
        "total_events_today": 0,
        "has_event_in_30_mins": 0,
        "has_event_in_15_mins": 0,
        "currently_in_event": 0,
        "next_grayson_event_name": None,
    }

    for line in events_text.split("\n"):
        if line in ["TODAY:", "TOMORROW:", ""]:
            continue
        try:
            time_str = line.split(":")[0].strip()
            if "T" not in time_str:
                features["total_events_today"] += 1
                continue

            event_time = datetime.fromisoformat(time_str)
            if event_time.tzinfo is not None:
                event_time = event_time.replace(tzinfo=None)

            diff_minutes = (event_time - now).total_seconds() / 60
            is_grayson = "grayson" in line.lower()

            if today_str := now.strftime("%Y-%m-%d"):
                if today_str in time_str:
                    features["total_events_today"] += 1
                    if is_grayson:
                        features["grayson_events_today"] += 1

            if 0 < diff_minutes < features["minutes_until_any_event"]:
                features["minutes_until_any_event"] = diff_minutes

            if is_grayson and 0 < diff_minutes < features["minutes_until_next_grayson_event"]:
                features["minutes_until_next_grayson_event"] = diff_minutes
                # grab the event name
                try:
                    name = line.split(": ", 1)[1].split("(")[0].strip()
                    features["next_grayson_event_name"] = name
                except:
                    pass

            if 0 < diff_minutes <= 30:
                features["has_event_in_30_mins"] = 1
            if 0 < diff_minutes <= 15:
                features["has_event_in_15_mins"] = 1
            if -30 <= diff_minutes <= 0:
                features["currently_in_event"] = 1

        except:
            continue

    return features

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
    }

def get_feature_vector(context):
    return [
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
    ]

def add_event(title: str, date: str, time: str, duration_minutes: int = 60) -> str:
    try:
        service = get_calendar_service()
        start = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
        end = start + timedelta(minutes=duration_minutes)
        event = {
            'summary': title,
            'start': {'dateTime': start.isoformat(), 'timeZone': 'America/Los_Angeles'},
            'end': {'dateTime': end.isoformat(), 'timeZone': 'America/Los_Angeles'},
        }
        service.events().insert(calendarId='primary', body=event).execute()
        return f"Event '{title}' added on {date} at {time}"
    except Exception as e:
        return f"Error: {e}"

# # test
# events = get_events()
# print(events)
# print("\nCalendar features:")
# print(parse_calendar_features(events))
# print("\nFull context:")
# print(get_full_context())