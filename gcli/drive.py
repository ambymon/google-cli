import os
import click
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload

from gcli.auth import get_service
from gcli.output import format_output, format_single, confirm_delete


def _get_drive():
    return get_service("drive", "v3")


@click.group()
@click.pass_context
def drive(ctx):
    """Google Drive commands."""
    pass


@drive.command("ls")
@click.argument("folder_id", default="root")
@click.pass_context
def drive_ls(ctx, folder_id):
    """List files in a folder."""
    service = _get_drive()
    query = f"'{folder_id}' in parents and trashed=false"
    results = service.files().list(q=query, pageSize=100,
                                    fields="files(id, name, mimeType, modifiedTime, size)").execute()
    files = results.get("files", [])

    data = [{"id": f["id"], "name": f["name"], "type": f["mimeType"].split(".")[-1],
             "modified": f.get("modifiedTime", "")[:10], "size": f.get("size", "-")} for f in files]

    format_output(data, [
        ("id", "ID", 35),
        ("name", "Name", 40),
        ("type", "Type", 15),
        ("modified", "Modified", 12),
        ("size", "Size", 10),
    ], use_json=ctx.obj.get("json"))


@drive.command("search")
@click.argument("query")
@click.pass_context
def drive_search(ctx, query):
    """Search files by name."""
    service = _get_drive()
    q = f"name contains '{query}' and trashed=false"
    results = service.files().list(q=q, pageSize=50,
                                    fields="files(id, name, mimeType, modifiedTime)").execute()
    files = results.get("files", [])

    data = [{"id": f["id"], "name": f["name"], "type": f["mimeType"].split(".")[-1],
             "modified": f.get("modifiedTime", "")[:10]} for f in files]

    format_output(data, [
        ("id", "ID", 35),
        ("name", "Name", 40),
        ("type", "Type", 15),
        ("modified", "Modified", 12),
    ], use_json=ctx.obj.get("json"))


@drive.command("upload")
@click.argument("local_path")
@click.option("--folder", "folder_id", default=None, help="Destination folder ID")
@click.pass_context
def drive_upload(ctx, local_path, folder_id):
    """Upload a file."""
    service = _get_drive()
    file_name = os.path.basename(local_path)
    metadata = {"name": file_name}
    if folder_id:
        metadata["parents"] = [folder_id]
    media = MediaFileUpload(local_path)
    result = service.files().create(body=metadata, media_body=media, fields="id, name").execute()
    format_single({"status": "uploaded", "id": result["id"], "name": result["name"]},
                  use_json=ctx.obj.get("json"))


@drive.command("download")
@click.argument("file_id")
@click.argument("local_path")
@click.pass_context
def drive_download(ctx, file_id, local_path):
    """Download a file."""
    service = _get_drive()
    request = service.files().get_media(fileId=file_id)
    with open(local_path, "wb") as f:
        downloader = MediaIoBaseDownload(f, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
    format_single({"status": "downloaded", "path": local_path}, use_json=ctx.obj.get("json"))


@drive.command("mkdir")
@click.argument("name")
@click.option("--parent", default=None, help="Parent folder ID")
@click.pass_context
def drive_mkdir(ctx, name, parent):
    """Create a folder."""
    service = _get_drive()
    metadata = {"name": name, "mimeType": "application/vnd.google-apps.folder"}
    if parent:
        metadata["parents"] = [parent]
    result = service.files().create(body=metadata, fields="id, name").execute()
    format_single({"status": "created", "id": result["id"], "name": result["name"]},
                  use_json=ctx.obj.get("json"))


@drive.command("delete")
@click.argument("file_id")
@click.pass_context
def drive_delete(ctx, file_id):
    """Delete a file (requires confirmation)."""
    service = _get_drive()
    file_info = service.files().get(fileId=file_id, fields="name").execute()
    if not confirm_delete(f"'{file_info['name']}' ({file_id})"):
        click.echo("Cancelled.")
        return
    service.files().delete(fileId=file_id).execute()
    format_single({"status": "deleted", "id": file_id}, use_json=ctx.obj.get("json"))
