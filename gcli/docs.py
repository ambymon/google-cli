import click

from gcli.auth import get_service
from gcli.output import format_output, format_single


def _get_docs():
    return get_service("docs", "v1")


def _get_drive():
    return get_service("drive", "v3")


@click.group()
@click.pass_context
def docs(ctx):
    """Google Docs commands."""
    pass


@docs.command("list")
@click.pass_context
def docs_list(ctx):
    """List all documents."""
    service = _get_drive()
    q = "mimeType='application/vnd.google-apps.document' and trashed=false"
    results = service.files().list(q=q, pageSize=50,
                                    fields="files(id, name, modifiedTime)").execute()
    files = results.get("files", [])

    data = [{"id": f["id"], "name": f["name"],
             "modified": f.get("modifiedTime", "")[:10]} for f in files]

    format_output(data, [
        ("id", "ID", 44),
        ("name", "Name", 40),
        ("modified", "Modified", 12),
    ], use_json=ctx.obj.get("json"))


@docs.command("read")
@click.argument("document_id")
@click.pass_context
def docs_read(ctx, document_id):
    """Read document content."""
    service = _get_docs()
    doc = service.documents().get(documentId=document_id).execute()

    text_parts = []
    for element in doc.get("body", {}).get("content", []):
        paragraph = element.get("paragraph")
        if paragraph:
            for run in paragraph.get("elements", []):
                text_run = run.get("textRun")
                if text_run:
                    text_parts.append(text_run.get("content", ""))

    content = "".join(text_parts)
    result = {
        "id": doc["documentId"],
        "title": doc.get("title", ""),
        "content": content,
    }
    format_single(result, use_json=ctx.obj.get("json"))


@docs.command("create")
@click.argument("title")
@click.option("--body", "body_text", default="", help="Initial content")
@click.pass_context
def docs_create(ctx, title, body_text):
    """Create a new document."""
    service = _get_docs()
    doc = service.documents().create(body={"title": title}).execute()
    doc_id = doc["documentId"]

    if body_text:
        service.documents().batchUpdate(documentId=doc_id, body={
            "requests": [{
                "insertText": {
                    "location": {"index": 1},
                    "text": body_text,
                }
            }]
        }).execute()

    format_single({
        "status": "created",
        "id": doc_id,
        "title": title,
        "url": f"https://docs.google.com/document/d/{doc_id}/edit",
    }, use_json=ctx.obj.get("json"))


@docs.command("append")
@click.argument("document_id")
@click.option("--text", required=True, help="Text to append")
@click.pass_context
def docs_append(ctx, document_id, text):
    """Append text to a document."""
    service = _get_docs()
    doc = service.documents().get(documentId=document_id).execute()
    end_index = doc["body"]["content"][-1]["endIndex"] - 1

    service.documents().batchUpdate(documentId=document_id, body={
        "requests": [{
            "insertText": {
                "location": {"index": end_index},
                "text": "\n" + text,
            }
        }]
    }).execute()

    format_single({"status": "appended", "id": document_id}, use_json=ctx.obj.get("json"))
