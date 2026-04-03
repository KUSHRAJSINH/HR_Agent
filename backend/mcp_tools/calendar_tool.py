from datetime import datetime, timedelta
from googleapiclient.discovery import build
from mcp_tools.gmail_tool import get_creds

def get_calendar_service():
    print("DEBUG [Calendar]: Building service...")
    creds = get_creds()
    service = build("calendar", "v3", credentials=creds)
    return service


def create_event(summary: str, start_time: str, end_time: str, attendees: list[str] = []):
    """
    Create a calander event
    start_time & end_time formate: '2026-03-20T10:00:00'
    """
    print(f"DEBUG [Calendar]: Executing create_event (summary={summary})")
    service= get_calendar_service()

    event= {
        'summary': summary,
        'start': {'dateTime': start_time, 'timeZone': 'Asia/Kolkata'},
        'end': {'dateTime': end_time, 'timeZone': 'Asia/Kolkata'},
        'attendees': [{'email': email} for email in attendees]
    }

    event = service.events().insert(calendarId='primary', body=event).execute()
    print(f"DEBUG [Calendar]: Event created successfully.")

    return f"Event created: {event.get('htmlLink')}"


def list_events():
    print("DEBUG [Calendar]: Executing list_events")
    service=get_calendar_service()

    now = datetime.utcnow().isoformat() + 'Z'

    events_result = service.events().list(
        calendarId='primary',
        timeMin=now,
        maxResults=5,
        singleEvents=True,
        orderBy='startTime'
    ).execute()

    events = events_result.get('items', [])
    print(f"DEBUG [Calendar]: Found {len(events)} events.")

    if not events:
        return "No upcoming events found."

    output = []
    for event in events:
        start = event['start'].get('dateTime', event['start'].get('date'))
        output.append(f"{event['summary']} at {start}")

    return "\n".join(output)