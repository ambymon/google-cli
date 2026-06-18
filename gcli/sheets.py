import json
import click

from gcli.auth import get_service
from gcli.output import format_output, format_single


def _get_sheets():
    return get_service("sheets", "v4")


def _get_drive():
    return get_service("drive", "v3")


@click.group()
@click.pass_context
def sheets(ctx):
    """Google Sheets commands."""
    pass


@sheets.command("list")
@click.pass_context
def sheets_list(ctx):
    """List all spreadsheets."""
    service = _get_drive()
    q = "mimeType='application/vnd.google-apps.spreadsheet' and trashed=false"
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


@sheets.command("read")
@click.argument("spreadsheet_id")
@click.option("--range", "cell_range", default=None, help="Cell range (e.g. A1:D10)")
@click.pass_context
def sheets_read(ctx, spreadsheet_id, cell_range):
    """Read data from a spreadsheet."""
    service = _get_sheets()
    if not cell_range:
        meta = service.spreadsheets().get(spreadsheetId=spreadsheet_id).execute()
        first_sheet = meta["sheets"][0]["properties"]["title"]
        cell_range = first_sheet

    result = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id, range=cell_range).execute()
    values = result.get("values", [])

    if ctx.obj.get("json"):
        click.echo(json.dumps(values, ensure_ascii=False, indent=2))
    else:
        if not values:
            click.echo("No data.")
            return
        for row in values:
            click.echo("\t".join(str(cell) for cell in row))


@sheets.command("write")
@click.argument("spreadsheet_id")
@click.option("--range", "cell_range", required=True, help="Cell range (e.g. A1)")
@click.option("--data", required=True, help="JSON array of arrays, e.g. [[1,2],[3,4]]")
@click.pass_context
def sheets_write(ctx, spreadsheet_id, cell_range, data):
    """Write data to a spreadsheet."""
    service = _get_sheets()
    values = json.loads(data)
    body = {"values": values}
    result = service.spreadsheets().values().update(
        spreadsheetId=spreadsheet_id, range=cell_range,
        valueInputOption="USER_ENTERED", body=body).execute()
    format_single({
        "status": "updated",
        "updated_cells": result.get("updatedCells", 0),
        "updated_range": result.get("updatedRange", ""),
    }, use_json=ctx.obj.get("json"))


@sheets.command("create")
@click.argument("title")
@click.pass_context
def sheets_create(ctx, title):
    """Create a new spreadsheet."""
    service = _get_sheets()
    body = {"properties": {"title": title}}
    result = service.spreadsheets().create(body=body, fields="spreadsheetId,spreadsheetUrl").execute()
    format_single({
        "status": "created",
        "id": result["spreadsheetId"],
        "url": result["spreadsheetUrl"],
    }, use_json=ctx.obj.get("json"))
