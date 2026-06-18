import base64
from email.mime.text import MIMEText

import click

from gcli.auth import get_service
from gcli.output import format_output, format_single


def _get_gmail():
    return get_service("gmail", "v1")


def _parse_message_headers(msg):
    """Extract useful headers from a Gmail message."""
    headers = msg.get("payload", {}).get("headers", [])
    header_map = {h["name"].lower(): h["value"] for h in headers}
    return {
        "id": msg["id"],
        "from": header_map.get("from", ""),
        "to": header_map.get("to", ""),
        "subject": header_map.get("subject", ""),
        "date": header_map.get("date", ""),
    }


def _get_body(payload):
    """Extract plain text body from message payload."""
    if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8")
    for part in payload.get("parts", []):
        result = _get_body(part)
        if result:
            return result
    return ""


def _create_message(to, subject, body, thread_id=None):
    """Create a Gmail-compatible message dict."""
    mime = MIMEText(body)
    mime["to"] = to
    mime["subject"] = subject
    raw = base64.urlsafe_b64encode(mime.as_bytes()).decode("utf-8")
    msg = {"raw": raw}
    if thread_id:
        msg["threadId"] = thread_id
    return msg


@click.group()
@click.pass_context
def mail(ctx):
    """Gmail commands."""
    pass


@mail.command("list")
@click.option("--max", "max_results", default=20, help="Number of messages")
@click.pass_context
def mail_list(ctx, max_results):
    """List recent messages."""
    service = _get_gmail()
    results = service.users().messages().list(userId="me", maxResults=max_results).execute()
    messages = results.get("messages", [])

    data = []
    for msg_ref in messages:
        msg = service.users().messages().get(userId="me", id=msg_ref["id"], format="metadata",
                                              metadataHeaders=["From", "Subject", "Date"]).execute()
        data.append(_parse_message_headers(msg))

    format_output(data, [
        ("id", "ID", 16),
        ("from", "From", 30),
        ("subject", "Subject", 40),
        ("date", "Date", 25),
    ], use_json=ctx.obj.get("json"))


@mail.command("search")
@click.argument("query")
@click.option("--max", "max_results", default=20, help="Number of results")
@click.pass_context
def mail_search(ctx, query, max_results):
    """Search messages."""
    service = _get_gmail()
    results = service.users().messages().list(userId="me", q=query, maxResults=max_results).execute()
    messages = results.get("messages", [])

    data = []
    for msg_ref in messages:
        msg = service.users().messages().get(userId="me", id=msg_ref["id"], format="metadata",
                                              metadataHeaders=["From", "Subject", "Date"]).execute()
        data.append(_parse_message_headers(msg))

    format_output(data, [
        ("id", "ID", 16),
        ("from", "From", 30),
        ("subject", "Subject", 40),
        ("date", "Date", 25),
    ], use_json=ctx.obj.get("json"))


@mail.command("read")
@click.argument("message_id")
@click.pass_context
def mail_read(ctx, message_id):
    """Read a message."""
    service = _get_gmail()
    msg = service.users().messages().get(userId="me", id=message_id, format="full").execute()
    info = _parse_message_headers(msg)
    info["body"] = _get_body(msg.get("payload", {}))
    format_single(info, use_json=ctx.obj.get("json"))


@mail.command("send")
@click.option("--to", required=True, help="Recipient email")
@click.option("--subject", required=True, help="Subject")
@click.option("--body", required=True, help="Message body")
@click.pass_context
def mail_send(ctx, to, subject, body):
    """Send a message."""
    service = _get_gmail()
    message = _create_message(to, subject, body)
    result = service.users().messages().send(userId="me", body=message).execute()
    format_single({"status": "sent", "id": result["id"]}, use_json=ctx.obj.get("json"))


@mail.command("reply")
@click.argument("message_id")
@click.option("--body", required=True, help="Reply body")
@click.pass_context
def mail_reply(ctx, message_id, body):
    """Reply to a message."""
    service = _get_gmail()
    original = service.users().messages().get(userId="me", id=message_id, format="metadata",
                                               metadataHeaders=["From", "Subject"]).execute()
    headers = {h["name"].lower(): h["value"] for h in original["payload"]["headers"]}
    to = headers.get("from", "")
    subject = "Re: " + headers.get("subject", "")
    message = _create_message(to, subject, body, thread_id=original.get("threadId"))
    result = service.users().messages().send(userId="me", body=message).execute()
    format_single({"status": "replied", "id": result["id"]}, use_json=ctx.obj.get("json"))


@mail.command("drafts")
@click.option("--max", "max_results", default=20, help="Number of drafts")
@click.pass_context
def mail_drafts(ctx, max_results):
    """List drafts."""
    service = _get_gmail()
    results = service.users().drafts().list(userId="me", maxResults=max_results).execute()
    drafts = results.get("drafts", [])

    data = []
    for draft in drafts:
        msg = service.users().drafts().get(userId="me", id=draft["id"]).execute()
        info = _parse_message_headers(msg.get("message", {}))
        info["draft_id"] = draft["id"]
        data.append(info)

    format_output(data, [
        ("draft_id", "Draft ID", 16),
        ("to", "To", 30),
        ("subject", "Subject", 40),
    ], use_json=ctx.obj.get("json"))


@mail.command("draft")
@click.option("--to", required=True, help="Recipient email")
@click.option("--subject", required=True, help="Subject")
@click.option("--body", required=True, help="Message body")
@click.pass_context
def mail_draft_create(ctx, to, subject, body):
    """Create a draft."""
    service = _get_gmail()
    message = _create_message(to, subject, body)
    result = service.users().drafts().create(userId="me", body={"message": message}).execute()
    format_single({"status": "draft_created", "id": result["id"]}, use_json=ctx.obj.get("json"))
