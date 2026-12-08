#!/usr/bin/env python3
"""
Seed Google Calendar with CMPE 295A / Oprina demo events.

Uses the same OAuth tokens as the live app (Supabase + encrypted calendar_tokens).
Run from project root:

  source venv/bin/activate
  python docs/_seed_demo_calendar_events.py

Optional:
  python docs/_seed_demo_calendar_events.py --email your@sjsu.edu
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

from dotenv import load_dotenv

load_dotenv(ROOT / ".env")
load_dotenv(ROOT / "backend" / ".env")

from oprina.tools.auth_utils import get_calendar_service

DEFAULT_EMAIL = "harshitha.vadavalli@sjsu.edu"
TIMEZONE = "America/Los_Angeles"

# Project-themed events for demo week (relative to "today" when script runs)
DEMO_EVENTS = [
    {
        "summary": "CMPE 295A — Oprina Advisor Check-in",
        "description": "Discuss Workbook 2 progress, evaluation results, and Semester B plan.",
        "day_offset": 0,
        "start_hour": 10,
        "start_minute": 0,
        "duration_minutes": 30,
        "location": "SJSU / Zoom",
    },
    {
        "summary": "Oprina — Multi-Agent Architecture Discussion",
        "description": "Team sync on root agent routing, email vs calendar agents, and Vertex deployment.",
        "day_offset": 0,
        "start_hour": 14,
        "start_minute": 0,
        "duration_minutes": 60,
        "location": "Team meeting",
    },
    {
        "summary": "CMPE 295A Team Demo Rehearsal",
        "description": "Full walkthrough: Bharath intro → UI demo → agents → deployment.",
        "day_offset": 1,
        "start_hour": 11,
        "start_minute": 0,
        "duration_minutes": 45,
        "location": "Project lab / Zoom",
    },
    {
        "summary": "Oprina Frontend UI Walkthrough",
        "description": "Dashboard layout, avatar panel, conversation UX, and Connected Apps.",
        "day_offset": 1,
        "start_hour": 15,
        "start_minute": 0,
        "duration_minutes": 30,
        "location": "Local dev demo",
    },
    {
        "summary": "CMPE 295B Sprint Planning — Oprina",
        "description": "Semester B: user study, extended evaluation, deployment hardening.",
        "day_offset": 2,
        "start_hour": 10,
        "start_minute": 0,
        "duration_minutes": 60,
        "location": "Team meeting",
    },
]


def get_user_id_by_email(email: str) -> str:
    supabase_url = os.getenv("SUPABASE_URL")
    service_key = os.getenv("SUPABASE_SERVICE_KEY")
    if not supabase_url or not service_key:
        raise RuntimeError("SUPABASE_URL and SUPABASE_SERVICE_KEY must be set in .env")

    url = f"{supabase_url}/rest/v1/users?email=eq.{email}&select=id,email"
    headers = {
        "apikey": service_key,
        "Authorization": f"Bearer {service_key}",
        "Content-Type": "application/json",
    }
    req = Request(url, headers=headers)
    try:
        with urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
    except HTTPError as e:
        raise RuntimeError(f"Supabase HTTP {e.code}: {e.read().decode()[:200]}")
    except URLError as e:
        raise RuntimeError(f"Cannot reach Supabase ({supabase_url}): {e.reason}")

    if not data:
        raise RuntimeError(f"No user found for email: {email}")
    return data[0]["id"]


def event_exists(service, calendar_id: str, summary: str, start_dt: datetime) -> bool:
    time_min = (start_dt - timedelta(minutes=1)).isoformat()
    time_max = (start_dt + timedelta(minutes=1)).isoformat()
    result = service.events().list(
        calendarId=calendar_id,
        timeMin=time_min,
        timeMax=time_max,
        singleEvents=True,
        q=summary,
    ).execute()
    for item in result.get("items", []):
        if item.get("summary") == summary:
            return True
    return False


def create_event(service, spec: dict, base_date: datetime) -> dict:
    start = base_date.replace(
        hour=spec["start_hour"],
        minute=spec["start_minute"],
        second=0,
        microsecond=0,
    ) + timedelta(days=spec["day_offset"])
    end = start + timedelta(minutes=spec["duration_minutes"])

    body = {
        "summary": spec["summary"],
        "description": spec["description"],
        "location": spec.get("location", ""),
        "start": {"dateTime": start.isoformat(), "timeZone": TIMEZONE},
        "end": {"dateTime": end.isoformat(), "timeZone": TIMEZONE},
    }
    return service.events().insert(calendarId="primary", body=body).execute()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--email", default=DEFAULT_EMAIL)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    print(f"Looking up user: {args.email}")
    user_id = get_user_id_by_email(args.email)
    print(f"User ID: {user_id}")

    service = get_calendar_service(user_id=user_id)
    if not service:
        raise RuntimeError(
            "Calendar not connected for this user. Open Oprina → Connect Apps → connect Google Calendar."
        )

    base = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    created = 0
    skipped = 0

    for spec in DEMO_EVENTS:
        start = base.replace(
            hour=spec["start_hour"],
            minute=spec["start_minute"],
            second=0,
            microsecond=0,
        ) + timedelta(days=spec["day_offset"])

        if event_exists(service, "primary", spec["summary"], start):
            print(f"  skip (exists): {spec['summary']}")
            skipped += 1
            continue

        if args.dry_run:
            print(f"  would create: {spec['summary']} @ {start.strftime('%Y-%m-%d %H:%M')}")
            created += 1
            continue

        event = create_event(service, spec, base)
        print(f"  created: {spec['summary']} → {event.get('htmlLink', event.get('id'))}")
        created += 1

    print(f"\nDone. created={created}, skipped={skipped}")
    print("In Oprina, try: What's on my calendar this week?")


if __name__ == "__main__":
    main()
