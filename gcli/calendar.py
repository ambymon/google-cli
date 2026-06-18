from datetime import datetime, timedelta

import click

from gcli.auth import get_service
from gcli.output import format_output, format_single, confirm_delete


def _get_calendar():
    return get_service("calendar", "v3")


@click.group()
@click.pass_context
def calendar(ctx):
    """Google Calendar commands."""
    pass


@calendar.command("events")
@click.option("--days", default=1, help="Number of days to show (default: 1)")
@click.pass_context
def calendar_events(ctx, days):
    """List upcoming events."""
    service = _get_calendar()
    now = datetime.utcnow()
    time_min = now.isoformat() + "Z"
    time_max = (now + timedelta(days=days)).isoformat() + "Z"

    results = service.events().list(
        calendarId="primary", timeMin=time_min, timeMax=time_max,
        singleEvents=True, orderBy="startTime", maxResults=50).execute()
    events = results.get("items", [])

    data = []
    for e in events:
        start = e["start"].get("dateTime", e["start"].get("date", ""))
        end = e["end"].get("dateTime", e["end"].get("date", ""))
        data.append({
            "id": e["id"],
            "title": e.get("summary", "(no title)"),
            "start": start,
            "end": end,
        })

    format_output(data, [
        ("id", "ID", 30),
        ("title", "Title", 35),
        ("start", "Start", 20),
        ("end", "End", 20),
    ], use_json=ctx.obj.get("json"))


@calendar.command("create")
@click.option("--title", required=True, help="Event title")
@click.option("--start", "start_time", required=True, help="Start time (YYYY-MM-DD HH:MM)")
@click.option("--end", "end_time", required=True, help="End time (YYYY-MM-DD HH:MM)")
@click.option("--description", default="", help="Event description")
@click.pass_context
def calendar_create(ctx, title, start_time, end_time, description):
    """Create an event."""
    service = _get_calendar()
    start_dt = datetime.strptime(start_time, "%Y-%m-%d %H:%M")
    end_dt = datetime.strptime(end_time, "%Y-%m-%d %H:%M")

    event = {
        "summary": title,
        "start": {"dateTime": start_dt.isoformat(), "timeZone": "Europe/Kyiv"},
        "end": {"dateTime": end_dt.isoformat(), "timeZone": "Europe/Kyiv"},
    }
    if description:
        event["description"] = description

    result = service.events().insert(calendarId="primary", body=event).execute()
    format_single({
        "status": "created",
        "id": result["id"],
        "title": result.get("summary", ""),
        "link": result.get("htmlLink", ""),
    }, use_json=ctx.obj.get("json"))


@calendar.command("edit")
@click.argument("event_id")
@click.option("--title", default=None, help="New title")
@click.option("--start", "start_time", default=None, help="New start (YYYY-MM-DD HH:MM)")
@click.option("--end", "end_time", default=None, help="New end (YYYY-MM-DD HH:MM)")
@click.option("--description", default=None, help="New description")
@click.pass_context
def calendar_edit(ctx, event_id, title, start_time, end_time, description):
    """Edit an event."""
    service = _get_calendar()
    event = service.events().get(calendarId="primary", eventId=event_id).execute()

    if title:
        event["summary"] = title
    if start_time:
        dt = datetime.strptime(start_time, "%Y-%m-%d %H:%M")
        event["start"] = {"dateTime": dt.isoformat(), "timeZone": "Europe/Kyiv"}
    if end_time:
        dt = datetime.strptime(end_time, "%Y-%m-%d %H:%M")
        event["end"] = {"dateTime": dt.isoformat(), "timeZone": "Europe/Kyiv"}
    if description is not None:
        event["description"] = description

    result = service.events().update(calendarId="primary", eventId=event_id, body=event).execute()
    format_single({
        "status": "updated",
        "id": result["id"],
        "title": result.get("summary", ""),
    }, use_json=ctx.obj.get("json"))


@calendar.command("delete")
@click.argument("event_id")
@click.pass_context
def calendar_delete(ctx, event_id):
    """Delete an event (requires confirmation)."""
    service = _get_calendar()
    event = service.events().get(calendarId="primary", eventId=event_id).execute()
    title = event.get("summary", event_id)

    if not confirm_delete(f"event '{title}'"):
        click.echo("Cancelled.")
        return

    service.events().delete(calendarId="primary", eventId=event_id).execute()
    format_single({"status": "deleted", "id": event_id}, use_json=ctx.obj.get("json"))
